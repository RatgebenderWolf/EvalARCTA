#!/usr/bin/env python3
"""EvalARCTA – CLI-Einstiegspunkt.

Beispiel:
    python evaluate.py --truth data/truth --hyp data/hypotheses/*

Wertet alle angegebenen Hypothese-Ordner (je ein Modell/Projektstand)
gegen die Truth-Daten aus und erzeugt CSV, Markdown-Report und PNG-Plots
in results/<zeitstempel>/. Zusätzlich wird results/history.csv für den
Verlaufsvergleich fortgeschrieben.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import sys
from pathlib import Path

from eval_stt import __version__
from eval_stt.alignment import alignment_markup
from eval_stt.export import master_row, write_master_csv
from eval_stt.history import append_history, read_history
from eval_stt.loader import load_dir, load_hyp_models, pair_samples, sum_optional
from eval_stt.metrics import aggregate, compute_pair_metrics
from eval_stt.plots import (
    plot_efficiency,
    plot_history,
    plot_metrics_overview,
    plot_wer_comparison,
)
from eval_stt.report import (
    write_markdown_report,
    write_per_file_csv,
    write_summary_csv,
)

DEFAULT_MODES = ["strict", "radio"]


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="EvalARCTA – STT/LLM-Transkriptionsevaluierung",
    )
    p.add_argument("--truth", required=True, type=Path,
                   help="Ordner mit Truth-JSONs (gelabelte Wahrheitsdaten)")
    p.add_argument("--hyp", required=True, nargs="+",
                   help="Ein oder mehrere Hypothese-Ordner (je Modell/Stand). "
                        "Globs wie data/hypotheses/* sind erlaubt.")
    p.add_argument("--out", type=Path, default=Path("results"),
                   help="Basis-Ausgabeordner (Standard: results/)")
    p.add_argument("--modes", nargs="+", default=DEFAULT_MODES,
                   choices=["strict", "radio"],
                   help="Normalisierungsmodi (Standard: strict radio)")
    p.add_argument("--run-id", default=None,
                   help="Bezeichnung des Laufs (Standard: Zeitstempel)")
    p.add_argument("--plots", action="store_true",
                   help="Zusätzlich PNG-Diagramme erzeugen (standardmäßig aus; "
                        "Hauptergebnis ist die Master-CSV in results/exports/)")
    return p.parse_args(argv)


def expand_hyp_sources(patterns: list[str]) -> list[Path]:
    """Ermittelt Hypothese-Quellordner.

    Akzeptiert sowohl Ordner (klassisch: ein Modell je Ordner) als auch
    einzelne JSON-Dateien (flaches Pipeline-Format) – bei Dateien dient der
    Elternordner als Quelle. So funktionieren `--hyp data/hypotheses` und
    `--hyp data/hypotheses/*` gleichermaßen.
    """
    dirs: list[Path] = []
    for pat in patterns:
        matched = [Path(p) for p in sorted(glob.glob(pat))]
        if not matched and Path(pat).exists():
            matched = [Path(pat)]
        for m in matched:
            if m.is_dir():
                dirs.append(m)
            elif m.is_file() and m.suffix.lower() == ".json":
                dirs.append(m.parent)
    # Duplikate entfernen, Reihenfolge erhalten
    seen = set()
    unique = []
    for d in dirs:
        if d.resolve() not in seen:
            seen.add(d.resolve())
            unique.append(d)
    return unique


def main(argv=None) -> int:
    args = parse_args(argv)
    now = dt.datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    file_stamp = now.strftime("%Y-%m-%d_%H%M%S")  # für chronologische Dateinamen
    run_id = args.run_id or now.strftime("%Y%m%d_%H%M%S")

    if not args.truth.is_dir():
        print(f"[FEHLER] Truth-Ordner nicht gefunden: {args.truth}")
        return 2
    truth = load_dir(args.truth)
    if not truth:
        print(f"[FEHLER] Keine Truth-JSONs in {args.truth}")
        return 2

    hyp_sources = expand_hyp_sources(args.hyp)
    if not hyp_sources:
        print(f"[FEHLER] Keine Hypothese-Ordner/-Dateien gefunden für: {args.hyp}")
        return 2

    # Modell-Serien aus allen Quellen sammeln (label -> {audio_key: Sample}).
    # Eine Quelle kann mehrere Modelle liefern (z. B. STT roh + STT+LLM).
    warnings: list[str] = []
    model_series: dict[str, dict] = {}
    for src in hyp_sources:
        series = load_hyp_models(src)
        if not series:
            warnings.append(f"Ordner ohne JSONs übersprungen: {src}")
            continue
        for label, samples in series.items():
            model_series.setdefault(label, {}).update(samples)
            for smp in samples.values():
                warnings.extend(smp.warnings)

    if not model_series:
        print(f"[FEHLER] Keine Hypothese-Modelle gefunden für: {args.hyp}")
        return 2

    print(f"EvalARCTA v{__version__} – Lauf {run_id}")
    print(f"Truth: {args.truth}  ({len(truth)} Dateien)")
    print(f"Modelle: {len(model_series)}  |  Modi: {', '.join(args.modes)}\n")

    all_per_file = []
    all_aggregates = []
    master_rows = []  # flache Zeilen für die Excel-Master-CSV
    align_for_report = {}
    total_duration = 0.0
    n_pairs_max = 0
    n_ref_words_strict = 0

    for model, hyp in sorted(model_series.items()):
        pairs, only_t, only_h = pair_samples(truth, hyp)
        if not pairs:
            warnings.append(f"Keine gemeinsamen Audios für Modell '{model}'")
            continue
        if only_t:
            warnings.append(
                f"'{model}': {len(only_t)} Truth-Audios ohne Hypothese "
                f"(z. B. {only_t[0]})"
            )
        if only_h:
            warnings.append(
                f"'{model}': {len(only_h)} Hypothese-Audios ohne Truth "
                f"(z. B. {only_h[0]})"
            )

        n_pairs_max = max(n_pairs_max, len(pairs))
        dur = sum(p.hyp.duration or p.truth.duration for p in pairs)
        total_duration = max(total_duration, dur)
        total_cost = sum_optional([p.hyp.cost_usd for p in pairs])
        total_runtime = sum_optional([p.hyp.runtime_seconds for p in pairs])

        print(f"• {model}: {len(pairs)} gepaarte Dateien")

        for mode in args.modes:
            pms = []
            for pr in pairs:
                m = compute_pair_metrics(pr.audio, pr.truth.text, pr.hyp.text, mode)
                m.model = model
                pms.append(m)
                master_rows.append(
                    master_row(run_id, timestamp, model, mode, pr, m)
                )
            all_per_file.extend(pms)
            agg = aggregate(model, mode, pms, dur, total_cost, total_runtime)
            all_aggregates.append(agg)
            print(f"    [{mode}] WER={agg.wer*100:.1f}%  "
                  f"Acc={agg.accuracy*100:.1f}%  "
                  f"Zahlen-Acc={'—' if agg.num_accuracy!=agg.num_accuracy else f'{agg.num_accuracy*100:.1f}%'}")

        # Alignment fürs Protokoll (Modus radio, falls vorhanden, sonst erster)
        amode = "radio" if "radio" in args.modes else args.modes[0]
        chunks = []
        for pr in pairs:
            chunks.append((pr.audio, alignment_markup(pr.truth.text, pr.hyp.text, amode)))
        align_for_report[(model, "alle Dateien")] = chunks

    if not all_aggregates:
        print("[FEHLER] Keine auswertbaren Paare gefunden.")
        return 1

    # Referenzwörter (strict) aus Aggregaten ziehen
    n_ref_words_strict = max(
        (a.n_ref_words for a in all_aggregates if a.mode == "strict"),
        default=0,
    )

    # Ausgabeordner
    run_dir = Path(args.out) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    write_per_file_csv(run_dir / "per_file_metrics.csv", all_per_file)
    write_summary_csv(run_dir / "summary.csv", all_aggregates)

    # Master-CSV (flach, Excel-tauglich) – nach Datum/Uhrzeit benannt, damit die
    # Dateien chronologisch sortieren. Dies ist das Haupt-Auswertungsergebnis.
    export_path = Path(args.out) / "exports" / f"{file_stamp}_auswertung.csv"
    write_master_csv(export_path, master_rows)

    # Verlauf fortschreiben (vor dem Plotten, damit aktueller Lauf enthalten ist)
    history_path = Path(args.out) / "history.csv"
    append_history(history_path, run_id, timestamp, all_aggregates)
    history_rows = read_history(history_path)

    plot_files: list[str] = []
    if args.plots:
        for mode in args.modes:
            f1 = run_dir / f"wer_vergleich_{mode}.png"
            plot_wer_comparison(all_aggregates, f1, mode)
            if f1.exists():
                plot_files.append(f1.name)
            f2 = run_dir / f"kennzahlen_vergleich_{mode}.png"
            plot_metrics_overview(all_aggregates, f2, mode)
            if f2.exists():
                plot_files.append(f2.name)
            f3 = run_dir / f"verlauf_wer_{mode}.png"
            plot_history(history_rows, f3, mode)
            if f3.exists():
                plot_files.append(f3.name)
            f4 = run_dir / f"effizienz_{mode}.png"
            plot_efficiency(all_aggregates, f4, mode)
            if f4.exists():
                plot_files.append(f4.name)

    corpus_info = {
        "n_pairs": n_pairs_max,
        "n_ref_words": n_ref_words_strict,
        "total_duration": total_duration,
        "n_models": len({a.model for a in all_aggregates}),
    }

    write_markdown_report(
        run_dir / "report.md", run_id, timestamp, all_aggregates, all_per_file,
        align_for_report, args.modes, corpus_info, plot_files, warnings,
    )

    # Run-Konfiguration für Reproduzierbarkeit
    with open(run_dir / "run_config.json", "w", encoding="utf-8") as f:
        json.dump({
            "run_id": run_id,
            "timestamp": timestamp,
            "tool_version": __version__,
            "truth_dir": str(args.truth),
            "hyp_dirs": [str(d) for d in hyp_sources],
            "modes": args.modes,
            "models": sorted({a.model for a in all_aggregates}),
        }, f, ensure_ascii=False, indent=2)

    print(f"\nFertig.")
    print(f"  - Master-CSV (Excel): {export_path}")
    print(f"  - Detail/Audit in:    {run_dir}  (report.md, summary.csv, per_file_metrics.csv)")
    if plot_files:
        print(f"  - {len(plot_files)} Diagramme (PNG) in {run_dir}")
    print(f"  - Verlauf: {history_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
