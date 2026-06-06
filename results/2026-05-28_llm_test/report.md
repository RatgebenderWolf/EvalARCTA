# Evaluierungsreport – 2026-05-28_llm_test

*Erstellt: 2026-06-06 13:33:16*

## Korpus

- Dateien (gepaart): **1**
- Referenzwörter gesamt (strict): **46**
- Audiodauer gesamt: **31.8 s**
- Verglichene Modelle: **3**
- Normalisierungsmodi: **strict, radio**


## Diagramme

![wer_vergleich_strict.png](wer_vergleich_strict.png)

![kennzahlen_vergleich_strict.png](kennzahlen_vergleich_strict.png)

![verlauf_wer_strict.png](verlauf_wer_strict.png)

![wer_vergleich_radio.png](wer_vergleich_radio.png)

![kennzahlen_vergleich_radio.png](kennzahlen_vergleich_radio.png)

![verlauf_wer_radio.png](verlauf_wer_radio.png)


## Ergebnisse – Modus: `strict`

| Modell | WER % | 95%-CI | CER % | Acc % | MER % | F1 % | Zahlen-Acc % | N (Wörter) |
|---|---|---|---|---|---|---|---|---|
| llm-korrektur-gpt4o | **0.0** | — | 0.0 | 100.0 | 0.0 | 100.0 | — | 46 |
| openai/whisper-large-v3 | **6.5** | — | 1.0 | 93.5 | 6.5 | 93.5 | — | 46 |
| nvidia/parakeet-tdt-0.6b-v3 | **10.9** | — | 9.4 | 89.1 | 10.9 | 92.1 | — | 46 |


## Ergebnisse – Modus: `radio`

| Modell | WER % | 95%-CI | CER % | Acc % | MER % | F1 % | Zahlen-Acc % | N (Wörter) |
|---|---|---|---|---|---|---|---|---|
| llm-korrektur-gpt4o | **0.0** | — | 0.0 | 100.0 | 0.0 | 100.0 | 100.0 | 46 |
| nvidia/parakeet-tdt-0.6b-v3 | **2.2** | — | 2.4 | 97.8 | 2.2 | 98.9 | 100.0 | 46 |
| openai/whisper-large-v3 | **6.5** | — | 2.0 | 93.5 | 6.5 | 93.5 | 91.7 | 46 |


## Per-Datei-Kennzahlen – Modus: `strict`

| Modell | Audio | WER % | S | D | I | C | N |
|---|---|---|---|---|---|---|---|
| nvidia/parakeet-tdt-0.6b-v3 | FF Funkübung_03.wav | 10.9 | 2 | 3 | 0 | 41 | 46 |
| openai/whisper-large-v3 | FF Funkübung_03.wav | 6.5 | 3 | 0 | 0 | 43 | 46 |
| llm-korrektur-gpt4o | FF Funkübung_03.wav | 0.0 | 0 | 0 | 0 | 46 | 46 |


## Per-Datei-Kennzahlen – Modus: `radio`

| Modell | Audio | WER % | S | D | I | C | N |
|---|---|---|---|---|---|---|---|
| nvidia/parakeet-tdt-0.6b-v3 | FF Funkübung_03.wav | 2.2 | 0 | 1 | 0 | 45 | 46 |
| openai/whisper-large-v3 | FF Funkübung_03.wav | 6.5 | 3 | 0 | 0 | 43 | 46 |
| llm-korrektur-gpt4o | FF Funkübung_03.wav | 0.0 | 0 | 0 | 0 | 46 | 46 |


## Fehleranalyse (Alignment)

_Legende:_ ~~truth~~→**hyp** = Substitution · ~~truth~~ = Auslassung · **+hyp+** = Einfügung. Modus: `radio`.


**nvidia/parakeet-tdt-0.6b-v3 — alle Dateien**

- FF Funkübung_03.wav: feuerwehr leiben von feuerwehr lehen ihre erste aufgabe lautet fahren sie zu den koordinaten 2 1 9 4 1 8 ich wiederhole 2 1 9 4 1 8 und geben sie dort ~~ihren~~ neuen standort bekannt kommen hier feuerwehr leiben verstanden kommen hier feuerwehr lehen ende


**openai/whisper-large-v3 — alle Dateien**

- FF Funkübung_03.wav: feuerwehr ~~leiben~~→**leuben** von feuerwehr lehen ihre erste aufgabe lautet fahren sie zu den koordinaten 2 1 9 4 1 8 ich wiederhole 2 1 9 4 1 ~~8~~→**ach** und geben sie dort ihren neuen standort bekannt kommen hier feuerwehr ~~leiben~~→**leuben** verstanden kommen hier feuerwehr lehen ende


**llm-korrektur-gpt4o — alle Dateien**

- FF Funkübung_03.wav: feuerwehr leiben von feuerwehr lehen ihre erste aufgabe lautet fahren sie zu den koordinaten 2 1 9 4 1 8 ich wiederhole 2 1 9 4 1 8 und geben sie dort ihren neuen standort bekannt kommen hier feuerwehr leiben verstanden kommen hier feuerwehr lehen ende


---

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
