"""Erzeugt die Outputs: per_file_metrics.csv, summary.csv, report.md."""

from __future__ import annotations

from pathlib import Path

from .csv_format import write_csv
from .metrics import AggregateMetrics, PairMetrics

METHODS_TEXT = """\
## Methoden (Metrik-Definitionen)

Verglichen wird ausschließlich der Wortinhalt der Transkription. Vor dem
Vergleich werden beide Texte normalisiert: Unicode-Normalisierung,
Kleinschreibung, Entfernen aller Satzzeichen und Vereinheitlichung der
Leerzeichen. Groß-/Kleinschreibung und Interpunktion haben damit keinen
Einfluss. Zeitstempel werden ignoriert.

Es werden zwei Normalisierungsmodi berichtet:

* **strict** – nur die oben genannte Grundnormalisierung. Zahlwörter und
  Ziffern werden wortwörtlich verglichen (z. B. *einundzwanzig* ≠ *21*,
  *zwo* ≠ *zwei*).
* **radio** – zusätzlich werden deutsche Zahlwörter und Ziffern in
  Einzelziffern zerlegt und Funk-Eigenheiten vereinheitlicht (*zwo* = 2).
  Dadurch wird die inhaltliche Korrektheit von Koordinaten gemessen,
  unabhängig von der sprachlichen Form.

**Kennzahlen** (S = Substitutionen, D = Deletionen, I = Insertionen,
C = korrekte Wörter, N = Wörter in der Referenz):

| Kennzahl | Definition | Interpretation |
|---|---|---|
| WER | (S+D+I)/N | Wortfehlerrate; **niedriger = besser** |
| Accuracy/WRR | 1 − WER | Worterkennungsrate |
| CER | Zeichenfehlerrate (Levenshtein auf Zeichen / Referenzzeichen) | feiner als WER bei Endungen/Komposita |
| MER | (S+D+I)/(S+D+I+C) | Match Error Rate; im Intervall [0,1] |
| WIL | Word Information Lost | informationstheoretisches Maß |
| Precision | C / (Wörter in Hypothese) | Anteil korrekter Hypothesewörter |
| Recall | C / N | Anteil getroffener Referenzwörter |
| F1 | 2·P·R/(P+R) | harmonisches Mittel |
| Zahlen-Accuracy | korrekte Ziffern-Token / Ziffern-Token gesamt | missionskritisch für Koordinaten |

Das **aggregierte WER** über den Korpus wird korrekt gewichtet berechnet
(Σ Fehler / Σ Referenzwörter), nicht als Mittelwert der Datei-WER.
Zusätzlich werden Mittelwert ± Standardabweichung der Datei-WER sowie ein
95-%-Bootstrap-Konfidenzintervall (2000 Resamples) angegeben.

**Stufen:** Jede Hypothese wird je Verarbeitungsstufe als eigene Serie
ausgewertet: `asr` (reiner STT-Output), `llm` (STT + LLM-Nachkorrektur ohne
Wissensbasis) und `llm_kb` (STT + LLM-Nachkorrektur mit Wissensbasis). Alle
Stufen beruhen auf demselben STT-Lauf; der Vergleich `llm` vs. `asr` zeigt den
Beitrag des LLM, `llm_kb` vs. `llm` den Beitrag der Wissensbasis. Dateien im
älteren Format liefern nur `asr` (`… (STT roh)`) und `llm_kb` (`… + <llm>`).

**Effizienz:** Sofern in den Daten vorhanden, werden je Modell die summierte
Laufzeit und die Kosten ausgewiesen sowie der **Real-Time-Factor (RTF)** =
Laufzeit / Audiodauer (kleiner = schneller als Echtzeit). Bei `llm` und
`llm_kb` umfassen Laufzeit/Kosten STT + LLM der jeweiligen Stufe, bei `asr`
nur den STT-Anteil.
"""


def _write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    # Deutsches Excel-Format: Semikolon als Trenner, Komma als Dezimalzeichen.
    write_csv(path, fieldnames, rows)


def write_per_file_csv(path: Path, per_file: list[PairMetrics]) -> None:
    if not per_file:
        return
    rows = []
    for m in per_file:
        d = m.as_row()
        rows.append(d)
    # model-Spalte vorne ergänzen, falls vorhanden via Attribut
    fieldnames = list(per_file[0].as_row().keys())
    if "model" not in fieldnames:
        fieldnames = ["model"] + fieldnames
    _write_csv(path, rows, fieldnames)


def write_summary_csv(path: Path, aggregates: list[AggregateMetrics]) -> None:
    if not aggregates:
        return
    rows = [a.as_row() for a in aggregates]
    _write_csv(path, rows, list(aggregates[0].as_row().keys()))


def _fmt_pct(x: float) -> str:
    if x != x:  # NaN
        return "—"
    return f"{x * 100:.1f}"


def _fmt_num(x: float, digits: int = 2) -> str:
    if x is None or x != x:  # None/NaN
        return "—"
    return f"{x:.{digits}f}"


def _summary_table(aggregates: list[AggregateMetrics], mode: str) -> str:
    aggs = sorted([a for a in aggregates if a.mode == mode], key=lambda a: a.wer)
    if not aggs:
        return "_(keine Daten)_\n"
    # Effizienz-Spalten nur zeigen, wenn überhaupt Daten vorhanden sind
    show_eff = any(
        (a.rtf == a.rtf) or (a.total_cost_usd == a.total_cost_usd) for a in aggs
    )
    eff_head = " RTF | Laufzeit s | Kosten $ |" if show_eff else ""
    eff_sep = "---|---|---|" if show_eff else ""
    head = (
        "| Modell | WER % | 95%-CI | CER % | Acc % | MER % | F1 % | "
        f"Zahlen-Acc % | N (Wörter) |{eff_head}\n"
        f"|---|---|---|---|---|---|---|---|---|{eff_sep}\n"
    )
    lines = []
    for a in aggs:
        ci = (
            f"{_fmt_pct(a.wer_ci_low)}–{_fmt_pct(a.wer_ci_high)}"
            if a.wer_ci_low == a.wer_ci_low else "—"
        )
        eff = ""
        if show_eff:
            eff = (
                f" {_fmt_num(a.rtf)} | {_fmt_num(a.total_runtime_seconds, 1)} | "
                f"{_fmt_num(a.total_cost_usd, 4)} |"
            )
        lines.append(
            f"| {a.model} | **{_fmt_pct(a.wer)}** | {ci} | {_fmt_pct(a.cer)} | "
            f"{_fmt_pct(a.accuracy)} | {_fmt_pct(a.mer)} | {_fmt_pct(a.f1)} | "
            f"{_fmt_pct(a.num_accuracy)} | {a.n_ref_words} |{eff}"
        )
    return head + "\n".join(lines) + "\n"


def write_markdown_report(
    path: Path,
    run_id: str,
    timestamp: str,
    aggregates: list[AggregateMetrics],
    per_file: list[PairMetrics],
    alignments: dict[tuple[str, str], list[tuple[str, str]]],
    modes: list[str],
    corpus_info: dict,
    plot_files: list[str],
    warnings: list[str],
) -> None:
    """Schreibt den protokollfertigen Markdown-Report."""
    lines: list[str] = []
    lines.append(f"# Evaluierungsreport – {run_id}\n")
    lines.append(f"*Erstellt: {timestamp}*\n")

    lines.append("## Korpus\n")
    lines.append(
        f"- Dateien (gepaart): **{corpus_info['n_pairs']}**\n"
        f"- Referenzwörter gesamt (strict): **{corpus_info['n_ref_words']}**\n"
        f"- Audiodauer gesamt: **{corpus_info['total_duration']:.1f} s**\n"
        f"- Verglichene Modelle: **{corpus_info['n_models']}**\n"
        f"- Normalisierungsmodi: **{', '.join(modes)}**\n"
    )
    if warnings:
        lines.append("\n> ⚠️ **Hinweise:**\n")
        for w in warnings:
            lines.append(f"> - {w}\n")

    if plot_files:
        lines.append("\n## Diagramme\n")
        for pf in plot_files:
            lines.append(f"![{pf}]({pf})\n")

    for mode in modes:
        lines.append(f"\n## Ergebnisse – Modus: `{mode}`\n")
        lines.append(_summary_table(aggregates, mode))

    # Per-Datei-Tabelle (je Modus)
    for mode in modes:
        lines.append(f"\n## Per-Datei-Kennzahlen – Modus: `{mode}`\n")
        lines.append(
            "| Modell | Audio | WER % | S | D | I | C | N |\n"
            "|---|---|---|---|---|---|---|---|"
        )
        for m in per_file:
            if m.mode != mode:
                continue
            model = getattr(m, "model", "")
            lines.append(
                f"| {model} | {m.audio} | {_fmt_pct(m.wer)} | "
                f"{m.substitutions} | {m.deletions} | {m.insertions} | "
                f"{m.hits} | {m.n_ref} |"
            )
        lines.append("")

    # Fehler-Alignment
    lines.append("\n## Fehleranalyse (Alignment)\n")
    lines.append(
        "_Legende:_ ~~truth~~→**hyp** = Substitution · ~~truth~~ = Auslassung · "
        "**+hyp+** = Einfügung. Modus: `radio`.\n"
    )
    for (model, audio), chunks in alignments.items():
        lines.append(f"\n**{model} — {audio}**\n")
        for label, markup in chunks:
            lines.append(f"- {label}: {markup}\n")

    lines.append("\n---\n")
    lines.append(METHODS_TEXT)

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
