#!/usr/bin/env python3
"""Funktionstest für EvalARCTA – prüft alle Module/Funktionen.

Kein externes Test-Framework nötig. Aufruf:
    python tests/test_functions.py

Deckt ab: numbers_de, normalize, loader (inkl. Pipeline-Format & Serien),
metrics (Paar + Aggregat + CI + Effizienz/RTF), alignment, report (CSV + MD),
history (Anhängen/Lesen/Schema-Migration) und plots (PNG-Erzeugung).
"""

from __future__ import annotations

import csv
import json
import math
import sys
import tempfile
from pathlib import Path

# Projektwurzel importierbar machen
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval_stt import __version__
from eval_stt.numbers_de import expand_numbers, _parse_number_word, _digits_of
from eval_stt.normalize import normalize_text, tokenize
from eval_stt.loader import (
    Sample, load_json_file, load_dir, pair_samples, model_name_for_dir,
    load_hyp_models, sum_optional, _meta_float,
)
from eval_stt.metrics import compute_pair_metrics, aggregate
from eval_stt.alignment import alignment_markup
from eval_stt.report import (
    write_per_file_csv, write_summary_csv, write_markdown_report,
)
from eval_stt.history import append_history, read_history, HISTORY_FIELDS
from eval_stt.plots import (
    plot_wer_comparison, plot_metrics_overview, plot_history, plot_efficiency,
)
from eval_stt.export import master_row, write_master_csv, MASTER_COLUMNS

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name}   {detail}")


# --------------------------------------------------------------------------
def test_numbers_de():
    print("\n[numbers_de]")
    check("Zahlwort einundzwanzig -> 21", _parse_number_word("einundzwanzig") == 21)
    check("zwo wird wie Ziffer erkannt", _parse_number_word("zwo") == 2)
    check("Nicht-Zahl -> None", _parse_number_word("feuerwehr") is None)
    check("_digits_of(418) == [4,1,8]", _digits_of(418) == ["4", "1", "8"])
    out = expand_numbers(["einundzwanzig", "neun", "acht"])
    check("expand_numbers zerlegt in Einzelziffern", out == ["2", "1", "9", "8"], str(out))
    out2 = expand_numbers(["zwo", "eins", "neun"])
    check("expand_numbers zwo/eins/neun -> 2 1 9", out2 == ["2", "1", "9"], str(out2))
    # 'und' und Artikel bleiben als Einzeltoken erhalten (keine Ziffer)
    out3 = expand_numbers(["und", "ein", "haus"])
    check("Standalone 'und'/'ein' nicht zu Ziffer", out3 == ["und", "ein", "haus"], str(out3))


def test_normalize():
    print("\n[normalize]")
    s = normalize_text("Deutschland, ist SCHÖN!", mode="strict")
    check("strict: lower + Satzzeichen weg + Umlaut bleibt", s == "deutschland ist schön", repr(s))
    r = normalize_text("Einundzwanzig Neun Acht", mode="radio")
    check("radio: Zahlwörter -> Einzelziffern", r == "2 1 9 8", repr(r))
    st = normalize_text("Einundzwanzig Neun", mode="strict")
    check("strict: Zahlwort bleibt Wort", st == "einundzwanzig neun", repr(st))
    check("tokenize liefert Liste", tokenize("a b c", "strict") == ["a", "b", "c"])
    check("Leerer Text -> leer", normalize_text("", "radio") == "")


def test_loader(tmp: Path):
    print("\n[loader]")
    # Helfer
    check("_meta_float liest Zahl", _meta_float({"x": "1.5"}, "x") == 1.5)
    check("_meta_float None bei fehlend", _meta_float({}, "x") is None)
    check("_meta_float None bei null", _meta_float({"x": None}, "x") is None)
    check("sum_optional summiert vorhandene", sum_optional([1.0, None, 2.0]) == 3.0)
    check("sum_optional None wenn alles None", sum_optional([None, None]) is None)

    # Truth-Ordner anlegen
    tdir = tmp / "truth"
    tdir.mkdir()
    (tdir / "a.json").write_text(json.dumps({
        "audio": "Funk_A.wav", "duration": 10.0, "model": "",
        "text": "florian melk von tank leiben kommen",
    }), encoding="utf-8")
    (tdir / "b.json").write_text(json.dumps({
        "audio": "Funk_B.wav", "duration": 5.0,
        "segments": [{"text": "hier"}, {"text": "tank leiben"}],
    }), encoding="utf-8")

    truth = load_dir(tdir)
    check("load_dir indiziert nach Audio-Key", set(truth) == {"funk_a", "funk_b"}, str(set(truth)))
    check("Text-Fallback aus segments", truth["funk_b"].text == "hier tank leiben", repr(truth["funk_b"].text))

    one = load_json_file(tdir / "a.json")
    check("load_json_file liefert Sample", isinstance(one, Sample) and one.audio == "Funk_A.wav")

    # Klassischer Hypothese-Ordner (model-Feld)
    hclass = tmp / "hyp_class"
    hclass.mkdir()
    (hclass / "a.json").write_text(json.dumps({
        "audio": "Funk_A.wav", "model": "whisper-x",
        "text": "florian melk von tank leuben kommen",
    }), encoding="utf-8")
    hc = load_dir(hclass)
    check("model_name_for_dir aus model-Feld", model_name_for_dir(hclass, hc) == "whisper-x")

    # Pipeline-Format (text + text_raw + stt/llm + Kosten/Laufzeit)
    hpipe = tmp / "hyp_pipe"
    hpipe.mkdir()
    (hpipe / "a_20260614.json").write_text(json.dumps({
        "audio": "Funk_A.wav",
        "text": "florian melk von tank leiben kommen",
        "text_raw": "florin milk von tank leuben kommen",
        "stt_model": "parakeet", "llm_model": "deepseek",
        "stt_runtime_seconds": 1.0, "llm_runtime_seconds": 0.5,
        "stt_cost_usd": 0.0001, "llm_cost_usd": 0.0002,
    }), encoding="utf-8")
    series = load_hyp_models(hpipe)
    labels = set(series)
    check("Pipeline: zwei Serien (roh + korrigiert)",
          labels == {"parakeet (STT roh)", "parakeet + deepseek"}, str(labels))
    corr = series["parakeet + deepseek"]["funk_a"]
    raw = series["parakeet (STT roh)"]["funk_a"]
    check("Korrigierte Serie nutzt text", "leiben" in corr.text)
    check("Rohe Serie nutzt text_raw", "leuben" in raw.text)
    check("Korrigiert: Kosten = STT+LLM", abs(corr.cost_usd - 0.0003) < 1e-9, str(corr.cost_usd))
    check("Roh: Kosten = nur STT", abs(raw.cost_usd - 0.0001) < 1e-9, str(raw.cost_usd))
    check("Korrigiert: Laufzeit = STT+LLM", abs(corr.runtime_seconds - 1.5) < 1e-9)

    # Paaren
    pairs, only_t, only_h = pair_samples(truth, hc)
    check("pair_samples paart gemeinsame Audios", len(pairs) == 1 and pairs[0].audio == "Funk_A.wav")
    check("pair_samples meldet nur_in_truth", only_t == ["funk_b"], str(only_t))
    return truth, series


def test_metrics():
    print("\n[metrics]")
    # Identischer Text -> WER 0
    m_eq = compute_pair_metrics("x", "tank leiben kommen", "tank leiben kommen", "strict")
    check("WER 0 bei identischem Text", m_eq.wer == 0.0 and m_eq.accuracy == 1.0)

    # Eine Substitution von dreien -> WER 1/3
    m = compute_pair_metrics("x", "tank leiben kommen", "tank leuben kommen", "strict")
    check("WER = 1/3 bei 1 Subst.", abs(m.wer - 1/3) < 1e-9, str(m.wer))
    check("Substitution gezählt", m.substitutions == 1 and m.hits == 2)

    # Zahlen-Accuracy im radio-Modus
    mn = compute_pair_metrics("x", "zwo eins neun", "zwo eins acht", "radio")
    check("Zahlen-Acc 2/3 bei 1 falscher Ziffer", abs(mn.num_accuracy - 2/3) < 1e-9, str(mn.num_accuracy))

    # Leere Referenz
    me = compute_pair_metrics("x", "", "extra wort", "strict")
    check("Leere Referenz -> WER 1.0", me.wer == 1.0 and me.insertions == 2)

    # Aggregat über mehrere Dateien + Effizienz
    pms = [
        compute_pair_metrics("a", "tank leiben kommen", "tank leuben kommen", "strict"),
        compute_pair_metrics("b", "hier pumpe persenbeug", "hier pumpe persenbeug", "strict"),
    ]
    for p in pms:
        p.model = "M"
    agg = aggregate("M", "strict", pms, total_duration=20.0,
                    total_cost=0.5, total_runtime=4.0)
    # gewichtetes WER = (1 Fehler) / (6 Ref-Wörter)
    check("Gewichtetes Korpus-WER = 1/6", abs(agg.wer - 1/6) < 1e-9, str(agg.wer))
    check("CI bei >=2 Dateien definiert", not math.isnan(agg.wer_ci_low))
    check("RTF = Laufzeit/Dauer = 0.2", abs(agg.rtf - 0.2) < 1e-9, str(agg.rtf))
    check("Kosten/Laufzeit übernommen", agg.total_cost_usd == 0.5 and agg.total_runtime_seconds == 4.0)

    # Aggregat ohne Effizienzdaten -> NaN
    agg2 = aggregate("M", "strict", pms, total_duration=20.0)
    check("Ohne Daten: RTF/Kosten NaN", math.isnan(agg2.rtf) and math.isnan(agg2.total_cost_usd))
    # Einzeldatei -> CI NaN
    agg1 = aggregate("M", "strict", pms[:1], total_duration=10.0)
    check("CI bei 1 Datei NaN", math.isnan(agg1.wer_ci_low))
    return agg, agg1


def test_alignment():
    print("\n[alignment]")
    mk = alignment_markup("tank leiben kommen", "tank leuben kommen", "strict")
    check("Substitution markiert (~~..~~→**..**)", "~~leiben~~→**leuben**" in mk, mk)
    md = alignment_markup("hier pumpe persenbeug", "hier pumpe", "strict")
    check("Deletion markiert (~~..~~)", "~~persenbeug~~" in md, md)
    mi = alignment_markup("hier pumpe", "hier pumpe extra", "strict")
    check("Insertion markiert (**+..+**)", "**+extra+**" in mi, mi)
    check("Leer -> _(leer)_", alignment_markup("", "", "strict") == "_(leer)_")


def test_report(tmp: Path, aggs, per_file):
    print("\n[report]")
    pf = tmp / "per_file.csv"
    write_per_file_csv(pf, per_file)
    rows = list(csv.DictReader(open(pf, encoding="utf-8"), delimiter=";"))
    check("per_file_metrics.csv geschrieben", pf.exists() and len(rows) == len(per_file))
    check("per_file hat model-Spalte", "model" in rows[0])

    sm = tmp / "summary.csv"
    write_summary_csv(sm, aggs)
    head = open(sm, encoding="utf-8").readline()
    check("summary.csv mit Semikolon getrennt", ";" in head and "," not in head, head.strip())
    check("summary.csv hat Effizienz-Spalten",
          all(c in head for c in ("total_cost_usd", "total_runtime_seconds", "rtf")), head.strip())
    # Dezimalzahlen mit Komma (deutsches Excel): WER-Wert enthält ein Komma.
    smrows = list(csv.DictReader(open(sm, encoding="utf-8"), delimiter=";"))
    check("summary.csv nutzt Dezimalkomma", any("," in r["wer"] for r in smrows),
          str([r["wer"] for r in smrows]))

    md = tmp / "report.md"
    write_markdown_report(md, "testrun", "2026-06-14 00:00:00", aggs, per_file,
                          {("M", "alle Dateien"): [("a.wav", "~~x~~→**y**")]},
                          ["strict"], {"n_pairs": 2, "n_ref_words": 6,
                          "total_duration": 20.0, "n_models": 1}, [], ["ein Hinweis"])
    text = md.read_text(encoding="utf-8")
    check("report.md enthält Korpus + Methoden", "## Korpus" in text and "## Methoden" in text)
    check("report.md zeigt Effizienz-Spalten (Daten vorhanden)", "RTF" in text and "Kosten $" in text)
    check("report.md enthält Warnung", "ein Hinweis" in text)


def test_history(tmp: Path, aggs):
    print("\n[history]")
    hp = tmp / "history.csv"
    # Simuliere ALTE history.csv ohne Effizienz-Spalten (Migrationstest)
    old_fields = HISTORY_FIELDS[:-3]
    with open(hp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=old_fields)
        w.writeheader()
        w.writerow({k: "" for k in old_fields} | {
            "run_id": "alt", "model": "OldModel", "mode": "strict", "wer": "0.5"})

    append_history(hp, "neu", "2026-06-14 00:00:00", aggs)
    rows = read_history(hp)
    header = open(hp, encoding="utf-8").readline().strip().split(";")
    check("Header auf neues Schema migriert", header == HISTORY_FIELDS, str(header[-3:]))
    check("Alte Zeile erhalten", any(r["run_id"] == "alt" for r in rows))
    old_wer = next(r["wer"] for r in rows if r["run_id"] == "alt")
    check("Alte Zahl auf Dezimalkomma migriert", old_wer == "0,5", old_wer)
    check("Neue Zeilen angehängt", any(r["run_id"] == "neu" for r in rows))
    old_row = next(r for r in rows if r["run_id"] == "alt")
    check("Alte Zeile: neue Spalten leer aufgefüllt", old_row["rtf"] == "")

    # Erneuter Lauf mit gleicher run_id ersetzt (dupliziert nicht)
    n_neu_before = sum(1 for r in rows if r["run_id"] == "neu")
    append_history(hp, "neu", "2026-06-14 01:00:00", aggs)
    rows2 = read_history(hp)
    n_neu_after = sum(1 for r in rows2 if r["run_id"] == "neu")
    check("gleiche run_id ersetzt (keine Dublette)", n_neu_after == n_neu_before,
          f"vorher {n_neu_before}, nachher {n_neu_after}")
    check("anderer Lauf ('alt') bleibt erhalten",
          any(r["run_id"] == "alt" for r in rows2))


def test_plots(tmp: Path, aggs):
    print("\n[plots]")
    p1 = tmp / "wer.png"; plot_wer_comparison(aggs, p1, "strict")
    p2 = tmp / "kennz.png"; plot_metrics_overview(aggs, p2, "strict")
    p3 = tmp / "eff.png"; plot_efficiency(aggs, p3, "strict")
    hist_rows = [{"run_id": "r1", "model": "M", "mode": "strict", "wer": "0.16"}]
    p4 = tmp / "hist.png"; plot_history(hist_rows, p4, "strict")
    check("plot_wer_comparison erzeugt PNG", p1.exists() and p1.stat().st_size > 0)
    check("plot_metrics_overview erzeugt PNG", p2.exists())
    check("plot_efficiency erzeugt PNG (Daten vorhanden)", p3.exists())
    check("plot_history erzeugt PNG", p4.exists())
    # Effizienz-Plot ohne Daten -> nichts
    from eval_stt.metrics import aggregate as agg_fn
    noeff = [a for a in aggs]
    p5 = tmp / "noeff.png"
    # künstlich NaN-Effizienz
    import dataclasses
    nan_aggs = [dataclasses.replace(a, rtf=float("nan"),
                total_cost_usd=float("nan")) for a in aggs]
    plot_efficiency(nan_aggs, p5, "strict")
    check("plot_efficiency ohne Daten erzeugt nichts", not p5.exists())


def test_export(tmp: Path):
    print("\n[export]")
    from eval_stt.loader import Pair
    truth = Sample(audio="A.wav", text="tank leiben kommen", duration=10.0)
    rec = {
        "stt_model": "stt-x", "llm_model": "llm-y",
        "stt_cost_usd": 0.001, "llm_cost_usd": 0.002,
        "stt_runtime_seconds": 2.0, "llm_runtime_seconds": 8.0,
    }
    hyp = Sample(audio="A.wav", text="tank leuben kommen", duration=10.0,
                 raw=rec, cost_usd=0.003, runtime_seconds=10.0)
    pair = Pair(audio="A.wav", truth=truth, hyp=hyp)
    m = compute_pair_metrics("A.wav", truth.text, hyp.text, "strict")

    # korrigierte Stufe
    row = master_row("run1", "2026-06-16 20:00:00",
                     "stt-x + llm-y", "strict", pair, m)
    check("Stufe = STT+LLM", row["stufe"] == "STT+LLM")
    check("stt_model gesetzt", row["stt_model"] == "stt-x")
    check("llm_model gesetzt", row["llm_model"] == "llm-y")
    check("cost_usd_total = 0,003", row["cost_usd_total"] == "0,003")
    check("runtime_s_total = 10", row["runtime_s_total"] == "10")
    check("rtf = 1 (10s/10s)", row["rtf"] == "1")
    check("alle Spalten vorhanden", set(row.keys()) >= set(MASTER_COLUMNS))

    # rohe Stufe: llm-Felder leer
    hyp_raw = Sample(audio="A.wav", text="tank leuben kommen", duration=10.0,
                     raw=rec, cost_usd=0.001, runtime_seconds=2.0)
    pair_raw = Pair(audio="A.wav", truth=truth, hyp=hyp_raw)
    row_raw = master_row("run1", "t", "stt-x (STT roh)", "strict", pair_raw, m)
    check("roh: Stufe = STT roh", row_raw["stufe"] == "STT roh")
    check("roh: llm_model leer", row_raw["llm_model"] == "")
    check("roh: llm_cost leer", row_raw["llm_cost_usd"] == "")

    # CSV schreiben + zurücklesen
    p = tmp / "master.csv"
    write_master_csv(p, [row, row_raw])
    with open(p, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    check("CSV: 2 Zeilen", len(rows) == 2)
    check("CSV: Header-Reihenfolge stimmt",
          list(rows[0].keys()) == MASTER_COLUMNS)
    check("CSV: Dezimalkomma bei wer", "," in rows[0]["wer"], rows[0]["wer"])


def test_cli_endtoend(tmp: Path):
    print("\n[CLI end-to-end]")
    import subprocess
    out = tmp / "results"
    hyp_dirs = [str(p) for p in sorted((ROOT / "data/hypotheses").iterdir())
                if p.is_dir()]
    r = subprocess.run(
        [sys.executable, str(ROOT / "evaluate.py"),
         "--truth", str(ROOT / "data/truth"),
         "--hyp", *hyp_dirs,
         "--out", str(out), "--run-id", "selftest"],
        capture_output=True, text=True)
    check("evaluate.py Exit 0", r.returncode == 0, r.stderr[-300:])
    run_dir = out / "selftest"
    for fn in ("report.md", "summary.csv", "per_file_metrics.csv", "run_config.json"):
        check(f"erzeugt: {fn}", (run_dir / fn).exists())
    check("history.csv erzeugt", (out / "history.csv").exists())
    # Master-CSV im exports-Ordner, nach Datum/Uhrzeit benannt
    exports = list((out / "exports").glob("*_auswertung.csv"))
    check("Master-CSV erzeugt", len(exports) == 1,
          f"gefunden: {[p.name for p in exports]}")
    if exports:
        with open(exports[0], "r", encoding="utf-8-sig") as f:
            mrows = list(csv.DictReader(f, delimiter=";"))
        check("Master-CSV hat Zeilen", len(mrows) > 0)
        check("Master-CSV hat stt_model-Spalte",
              "stt_model" in (mrows[0].keys() if mrows else []))
    # Standardmäßig keine Diagramme
    check("keine PNGs (Diagramme aus)", not list(run_dir.glob("*.png")))
    cfg = json.loads((run_dir / "run_config.json").read_text())
    check("run_config nennt Tool-Version", cfg.get("tool_version") == __version__)


def main():
    print(f"EvalARCTA Funktionstest – v{__version__}")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        test_numbers_de()
        test_normalize()
        _, _ = test_loader(tmp)
        agg, agg1 = test_metrics()
        test_alignment()
        # per_file/aggregate-Material für report/plots
        pms = [compute_pair_metrics("a", "tank leiben kommen", "tank leuben kommen", "strict")]
        pms[0].model = "M"
        aggs = [agg]
        test_report(tmp, aggs, pms)
        test_history(tmp, aggs)
        test_plots(tmp, aggs)
        test_export(tmp)
        test_cli_endtoend(tmp)

    print(f"\n{'='*40}\nErgebnis: {PASS} bestanden, {FAIL} fehlgeschlagen")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
