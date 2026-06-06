"""Visuelles Fehler-Alignment (Diff) für den Markdown-Report.

Erzeugt aus Truth/Hypothese eine lesbare Markierung der Fehler:
  * Substitution: ~~truth~~→**hyp**
  * Deletion:     ~~truth~~ (vom STT/LLM ausgelassen)
  * Insertion:    **+hyp+** (vom STT/LLM zusätzlich erzeugt)
"""

from __future__ import annotations

import jiwer

from .normalize import normalize_text


def alignment_markup(truth_text: str, hyp_text: str, mode: str) -> str:
    """Gibt eine Markdown-Zeichenkette mit markierten Fehlern zurück."""
    ref_norm = normalize_text(truth_text, mode=mode)
    hyp_norm = normalize_text(hyp_text, mode=mode)
    ref = ref_norm.split()
    hyp = hyp_norm.split()

    if not ref and not hyp:
        return "_(leer)_"

    out = jiwer.process_words(ref_norm or " ", hyp_norm or " ")
    parts: list[str] = []
    for chunk in out.alignments[0]:
        r = ref[chunk.ref_start_idx:chunk.ref_end_idx]
        h = hyp[chunk.hyp_start_idx:chunk.hyp_end_idx]
        if chunk.type == "equal":
            parts.extend(r)
        elif chunk.type == "substitute":
            for rt, ht in zip(r, h):
                parts.append(f"~~{rt}~~→**{ht}**")
        elif chunk.type == "delete":
            parts.extend(f"~~{rt}~~" for rt in r)
        elif chunk.type == "insert":
            parts.extend(f"**+{ht}+**" for ht in h)
    return " ".join(parts)
