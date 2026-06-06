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
from eval_stt.history import append_history, read_history
from eval_stt.loader import load_dir, model_name_for_dir, pair_samples
from eval_stt.metrics import aggregate, compute_pair_metrics
from eval_stt.plots import (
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
    p.add_argument("--no-plots", action="store_true",
                   help="Keine PNG-Diagramme erzeugen")
    return p.parse_args(argv)


def expand_hyp_dirs(patterns: list[str]) -> list[Path]:
    dirs: list[Path] = []
    for pat in patterns:
        matched = [Path(p) for p in sorted(glob.glob(pat))]
        if not matched and Path(pat).exists():
            matched = [Path(pat)]
        for m in matched:
            if m.is_dir():
                dirs.append(m)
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
    timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    run_id = args.run_id or dt.datetime.now().strftime("%Y%m%d_%H%M%S")

    if not args.truth.is_dir():
        print(f"[FEHLER] Truth-Ordner nicht gefunden: {args.truth}")
        return 2
    truth = load_dir(args.truth)
    if not truth:
        print(f"[FEHLER] Keine Truth-JSONs in {args.truth}")
        return 2

    hyp_dirs = expand_hyp_dirs(args.hyp)
    if not hyp_dirs:
        print(f"[FEHLER] Keine Hypothese-Ordner gefunden für: {args.hyp}")
        return 2

    print(f"EvalARCTA v{__version__} – Lauf {run_id}")
    print(f"Truth: {args.truth}  ({len(truth)} Dateien)")
    print(f"Modelle: {len(hyp_dirs)}  |  Modi: {', '.join(args.modes)}\n")

    all_per_file = []
    all_aggregates = []
    align_for_report = {}
    warnings: list[str] = []
    total_duration = 0.0
    n_pairs_max = 0
    n_ref_words_strict = 0

    for hdir in hyp_dirs:
        hyp = load_dir(hdir)
        if not hyp:
            warnings.append(f"Ordner ohne JSONs übersprungen: {hdir}")
            continue
        model = model_name_for_dir(hdir, hyp)
        pairs, only_t, only_h = pair_samples(truth, hyp)
        if not pairs:
            warnings.append(f"Keine gemeinsamen Audios für Modell '{model}' ({hdir})")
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

        print(f"• {model}: {len(pairs)} gepaarte Dateien")

        for mode in args.modes:
            pms = []
            for pr in pairs:
                m = compute_pair_metrics(pr.audio, pr.truth.text, pr.hyp.text, mode)
                m.model = model
                pms.append(m)
            all_per_file.extend(pms)
            agg = aggregate(model, mode, pms, dur)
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

    # Verlauf fortschreiben (vor dem Plotten, damit aktueller Lauf enthalten ist)
    history_path = Path(args.out) / "history.csv"
    append_history(history_path, run_id, timestamp, all_aggregates)
    history_rows = read_history(history_path)

    plot_files: list[str] = []
    if not args.no_plots:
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
            "hyp_dirs": [str(d) for d in hyp_dirs],
            "modes": args.modes,
            "models": sorted({a.model for a in all_aggregates}),
        }, f, ensure_ascii=False, indent=2)

    print(f"\nFertig. Ergebnisse in: {run_dir}")
    print(f"  - report.md, summary.csv, per_file_metrics.csv")
    if plot_files:
        print(f"  - {len(plot_files)} Diagramme (PNG)")
    print(f"  - Verlauf: {history_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
