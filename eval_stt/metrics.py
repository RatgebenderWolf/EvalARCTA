"""Kennzahlen-Berechnung für den Transkriptionsvergleich.

Verwendete Metriken (siehe README für die Definitionen):
  * WER  – Word Error Rate = (S+D+I)/N
  * S/D/I/C/N – Substitutionen, Deletionen, Insertionen, Treffer, Ref-Wörter
  * Accuracy/WRR = 1 - WER
  * CER  – Character Error Rate
  * MER  – Match Error Rate
  * WIL/WIP – Word Information Lost / Preserved
  * Precision/Recall/F1 auf Wortebene
  * Zahlen-Accuracy – Trefferquote auf Ziffern-Token (Funk-Modus)
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass

import jiwer

from .normalize import normalize_text


@dataclass
class PairMetrics:
    """Kennzahlen für ein einzelnes Truth/Hypothese-Paar (in einem Modus)."""

    audio: str
    mode: str
    n_ref: int          # Referenzwörter (N)
    n_hyp: int          # Hypothesewörter
    hits: int           # C (korrekte Wörter)
    substitutions: int  # S
    deletions: int      # D
    insertions: int     # I
    wer: float
    cer: float
    mer: float
    wil: float
    wip: float
    accuracy: float     # 1 - WER (WRR)
    precision: float
    recall: float
    f1: float
    num_ref: int        # Anzahl Ziffern-Token in der Referenz
    num_hits: int       # davon korrekt erkannt
    num_accuracy: float
    model: str = ""     # wird nach der Berechnung gesetzt

    def as_row(self) -> dict:
        d = asdict(self)
        # model nach vorne sortieren
        return {"model": d.pop("model"), **d}


def _number_accuracy(alignments, ref_tokens, hyp_tokens) -> tuple[int, int]:
    """Trefferquote auf Ziffern-Token anhand des jiwer-Alignments.

    Zählt Referenz-Token, die aus einer einzelnen Ziffer bestehen, und
    wie viele davon im Alignment als 'equal' markiert sind.
    """
    num_ref = 0
    num_hits = 0
    for chunk in alignments:
        if chunk.type == "equal":
            for r_idx in range(chunk.ref_start_idx, chunk.ref_end_idx):
                if ref_tokens[r_idx].isdigit():
                    num_ref += 1
                    num_hits += 1
        elif chunk.type in ("substitute", "delete"):
            for r_idx in range(chunk.ref_start_idx, chunk.ref_end_idx):
                if ref_tokens[r_idx].isdigit():
                    num_ref += 1
    return num_ref, num_hits


def compute_pair_metrics(audio: str, truth_text: str, hyp_text: str, mode: str) -> PairMetrics:
    """Berechnet alle Kennzahlen für ein Paar in einem Normalisierungsmodus."""
    ref_norm = normalize_text(truth_text, mode=mode)
    hyp_norm = normalize_text(hyp_text, mode=mode)
    ref_tokens = ref_norm.split()
    hyp_tokens = hyp_norm.split()

    n_ref = len(ref_tokens)
    n_hyp = len(hyp_tokens)

    # Sonderfall: leere Referenz
    if n_ref == 0:
        wer = 0.0 if n_hyp == 0 else 1.0
        return PairMetrics(
            audio=audio, mode=mode, n_ref=0, n_hyp=n_hyp,
            hits=0, substitutions=0, deletions=0, insertions=n_hyp,
            wer=wer, cer=wer, mer=wer, wil=wer, wip=1.0 - wer,
            accuracy=1.0 - wer, precision=0.0, recall=0.0, f1=0.0,
            num_ref=0, num_hits=0, num_accuracy=1.0,
        )

    out = jiwer.process_words(ref_norm, hyp_norm)
    s, d, i, c = out.substitutions, out.deletions, out.insertions, out.hits

    # Zeichenfehlerrate (auf normalisiertem Text)
    cer = jiwer.cer(ref_norm, hyp_norm) if ref_norm else (0.0 if not hyp_norm else 1.0)

    # Precision/Recall/F1 auf Wortebene (basierend auf Treffern)
    precision = c / n_hyp if n_hyp else 0.0
    recall = c / n_ref if n_ref else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    num_ref, num_hits = _number_accuracy(out.alignments[0], ref_tokens, hyp_tokens)
    num_accuracy = (num_hits / num_ref) if num_ref else float("nan")

    return PairMetrics(
        audio=audio, mode=mode, n_ref=n_ref, n_hyp=n_hyp,
        hits=c, substitutions=s, deletions=d, insertions=i,
        wer=out.wer, cer=cer, mer=out.mer, wil=out.wil, wip=out.wip,
        accuracy=1.0 - out.wer, precision=precision, recall=recall, f1=f1,
        num_ref=num_ref, num_hits=num_hits, num_accuracy=num_accuracy,
    )


@dataclass
class AggregateMetrics:
    """Korpus-Aggregat für ein Modell in einem Modus."""

    model: str
    mode: str
    n_files: int
    n_ref_words: int
    total_duration: float
    # korrekt gewichtet: Summe Fehler / Summe Referenzwörter
    wer: float
    cer: float
    mer: float
    wil: float
    accuracy: float
    precision: float
    recall: float
    f1: float
    num_accuracy: float
    # Verteilung der Datei-WER
    wer_mean: float
    wer_std: float
    wer_ci_low: float
    wer_ci_high: float
    substitutions: int
    deletions: int
    insertions: int
    hits: int
    # Effizienz (NaN = keine Daten vorhanden)
    total_cost_usd: float = float("nan")
    total_runtime_seconds: float = float("nan")
    rtf: float = float("nan")  # Real-Time-Factor = Laufzeit / Audiodauer

    def as_row(self) -> dict:
        return asdict(self)


def _bootstrap_wer_ci(
    per_file_errors: list[tuple[int, int]], n_boot: int = 2000, seed: int = 42
) -> tuple[float, float]:
    """95%-Bootstrap-Konfidenzintervall für das aggregierte WER.

    per_file_errors: Liste von (Fehler, Referenzwörter) je Datei.
    """
    if len(per_file_errors) < 2:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    n = len(per_file_errors)
    wers = []
    for _ in range(n_boot):
        sample = [per_file_errors[rng.randrange(n)] for _ in range(n)]
        err = sum(e for e, _ in sample)
        ref = sum(r for _, r in sample)
        wers.append(err / ref if ref else 0.0)
    wers.sort()
    lo = wers[int(0.025 * n_boot)]
    hi = wers[int(0.975 * n_boot)]
    return (lo, hi)


def aggregate(model: str, mode: str, pair_metrics: list[PairMetrics],
              total_duration: float,
              total_cost: float | None = None,
              total_runtime: float | None = None) -> AggregateMetrics:
    """Aggregiert Datei-Kennzahlen korrekt gewichtet zu Korpus-Kennzahlen.

    ``total_cost`` / ``total_runtime`` sind optionale Effizienz-Summen über die
    gepaarten Dateien (None, wenn nicht in den Daten vorhanden). Daraus wird der
    Real-Time-Factor (Laufzeit / Audiodauer) berechnet.
    """
    n_files = len(pair_metrics)
    S = sum(m.substitutions for m in pair_metrics)
    D = sum(m.deletions for m in pair_metrics)
    I = sum(m.insertions for m in pair_metrics)
    C = sum(m.hits for m in pair_metrics)
    N = sum(m.n_ref for m in pair_metrics)
    n_hyp_total = sum(m.n_hyp for m in pair_metrics)

    wer = (S + D + I) / N if N else 0.0
    mer = (S + D + I) / (S + D + I + C) if (S + D + I + C) else 0.0
    accuracy = 1.0 - wer

    precision = C / n_hyp_total if n_hyp_total else 0.0
    recall = C / N if N else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    # CER & WIL gewichtet über Referenzwörter mitteln (gute Näherung)
    cer = (sum(m.cer * m.n_ref for m in pair_metrics) / N) if N else 0.0
    wil = (sum(m.wil * m.n_ref for m in pair_metrics) / N) if N else 0.0

    num_ref_total = sum(m.num_ref for m in pair_metrics)
    num_hits_total = sum(m.num_hits for m in pair_metrics)
    num_accuracy = (num_hits_total / num_ref_total) if num_ref_total else float("nan")

    file_wers = [m.wer for m in pair_metrics]
    wer_mean = sum(file_wers) / n_files if n_files else 0.0
    wer_std = (
        (sum((w - wer_mean) ** 2 for w in file_wers) / (n_files - 1)) ** 0.5
        if n_files > 1 else 0.0
    )
    ci_low, ci_high = _bootstrap_wer_ci(
        [(m.substitutions + m.deletions + m.insertions, m.n_ref) for m in pair_metrics]
    )

    cost = total_cost if total_cost is not None else float("nan")
    runtime = total_runtime if total_runtime is not None else float("nan")
    rtf = (runtime / total_duration) if (runtime == runtime and total_duration) else float("nan")

    return AggregateMetrics(
        model=model, mode=mode, n_files=n_files, n_ref_words=N,
        total_duration=total_duration, wer=wer, cer=cer, mer=mer, wil=wil,
        accuracy=accuracy, precision=precision, recall=recall, f1=f1,
        num_accuracy=num_accuracy, wer_mean=wer_mean, wer_std=wer_std,
        wer_ci_low=ci_low, wer_ci_high=ci_high,
        substitutions=S, deletions=D, insertions=I, hits=C,
        total_cost_usd=cost, total_runtime_seconds=runtime, rtf=rtf,
    )
