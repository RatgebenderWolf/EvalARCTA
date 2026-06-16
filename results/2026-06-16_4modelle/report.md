# Evaluierungsreport – 2026-06-16_4modelle

*Erstellt: 2026-06-16 20:55:50*

## Korpus

- Dateien (gepaart): **7**
- Referenzwörter gesamt (strict): **304**
- Audiodauer gesamt: **271.0 s**
- Verglichene Modelle: **8**
- Normalisierungsmodi: **strict, radio**


## Ergebnisse – Modus: `strict`

| Modell | WER % | 95%-CI | CER % | Acc % | MER % | F1 % | Zahlen-Acc % | N (Wörter) | RTF | Laufzeit s | Kosten $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | **19.7** | 9.3–29.8 | 13.0 | 80.3 | 19.4 | 83.1 | — | 304 | 5.37 | 1456.5 | 0.0328 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | **20.4** | 8.5–32.5 | 12.4 | 79.6 | 20.1 | 82.6 | — | 304 | 5.47 | 1481.7 | 0.0557 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | **24.0** | 14.1–32.7 | 14.5 | 76.0 | 23.5 | 78.8 | — | 304 | 5.02 | 1361.3 | 0.0469 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | **24.7** | 13.9–34.7 | 15.0 | 75.3 | 23.9 | 78.6 | — | 304 | 5.18 | 1404.3 | 0.0372 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | **34.9** | 27.3–43.3 | 15.6 | 65.1 | 34.1 | 68.4 | — | 304 | 0.19 | 51.5 | 0.0045 |
| microsoft/mai-transcribe-1.5 (STT roh) | **35.5** | 29.4–42.5 | 15.4 | 64.5 | 34.6 | 68.5 | — | 304 | 0.18 | 49.7 | 0.0197 |
| openai/whisper-large-v3 (STT roh) | **35.5** | 29.7–41.2 | 16.3 | 64.5 | 34.6 | 67.5 | — | 304 | 0.25 | 67.3 | 0.0045 |
| mistralai/voxtral-mini-transcribe (STT roh) | **66.4** | 29.6–142.2 | 23.1 | 33.6 | 49.9 | 58.6 | — | 304 | 0.13 | 35.6 | 0.0078 |


## Ergebnisse – Modus: `radio`

| Modell | WER % | 95%-CI | CER % | Acc % | MER % | F1 % | Zahlen-Acc % | N (Wörter) | RTF | Laufzeit s | Kosten $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | **13.5** | 6.8–21.4 | 7.3 | 86.5 | 13.3 | 88.7 | 96.6 | 311 | 5.47 | 1481.7 | 0.0557 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | **13.5** | 7.0–22.2 | 7.8 | 86.5 | 13.3 | 89.4 | 96.6 | 311 | 5.37 | 1456.5 | 0.0328 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | **17.4** | 9.2–26.9 | 8.8 | 82.6 | 16.9 | 85.6 | 93.1 | 311 | 5.02 | 1361.3 | 0.0469 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | **17.7** | 10.5–26.3 | 9.8 | 82.3 | 17.1 | 85.5 | 96.6 | 311 | 5.18 | 1404.3 | 0.0372 |
| microsoft/mai-transcribe-1.5 (STT roh) | **27.7** | 20.7–35.6 | 9.3 | 72.3 | 27.0 | 75.2 | 100.0 | 311 | 0.18 | 49.7 | 0.0197 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | **28.3** | 22.0–36.6 | 10.6 | 71.7 | 27.7 | 75.0 | 96.6 | 311 | 0.19 | 51.5 | 0.0045 |
| openai/whisper-large-v3 (STT roh) | **28.3** | 20.7–36.4 | 10.7 | 71.7 | 27.5 | 75.0 | 96.6 | 311 | 0.25 | 67.3 | 0.0045 |
| mistralai/voxtral-mini-transcribe (STT roh) | **58.5** | 22.0–137.6 | 17.4 | 41.5 | 44.2 | 65.1 | 96.6 | 311 | 0.13 | 35.6 | 0.0078 |


## Per-Datei-Kennzahlen – Modus: `strict`

| Modell | Audio | WER % | S | D | I | C | N |
|---|---|---|---|---|---|---|---|
| microsoft/mai-transcribe-1.5 (STT roh) | Ausrückemeldung.wav | 38.5 | 6 | 3 | 1 | 17 | 26 |
| microsoft/mai-transcribe-1.5 (STT roh) | Brandeinsatz.wav | 45.5 | 15 | 5 | 0 | 24 | 44 |
| microsoft/mai-transcribe-1.5 (STT roh) | Buchstabieren.wav | 31.0 | 8 | 0 | 1 | 21 | 29 |
| microsoft/mai-transcribe-1.5 (STT roh) | Hochwassereinsatz.wav | 28.6 | 16 | 0 | 2 | 47 | 63 |
| microsoft/mai-transcribe-1.5 (STT roh) | Koordinaten.wav | 47.4 | 16 | 11 | 0 | 30 | 57 |
| microsoft/mai-transcribe-1.5 (STT roh) | Sturm Aufräumarbeiten.wav | 27.8 | 9 | 0 | 1 | 27 | 36 |
| microsoft/mai-transcribe-1.5 (STT roh) | Verkehrsunfall.wav | 28.6 | 10 | 1 | 3 | 38 | 49 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 0.0 | 0 | 0 | 0 | 26 | 26 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 34.1 | 10 | 5 | 0 | 29 | 44 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 9.5 | 5 | 0 | 1 | 58 | 63 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Koordinaten.wav | 45.6 | 15 | 8 | 3 | 34 | 57 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 8.3 | 3 | 0 | 0 | 33 | 36 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 20.4 | 7 | 2 | 1 | 40 | 49 |
| mistralai/voxtral-mini-transcribe (STT roh) | Ausrückemeldung.wav | 42.3 | 7 | 4 | 0 | 15 | 26 |
| mistralai/voxtral-mini-transcribe (STT roh) | Brandeinsatz.wav | 34.1 | 9 | 6 | 0 | 29 | 44 |
| mistralai/voxtral-mini-transcribe (STT roh) | Buchstabieren.wav | 17.2 | 5 | 0 | 0 | 24 | 29 |
| mistralai/voxtral-mini-transcribe (STT roh) | Hochwassereinsatz.wav | 28.6 | 14 | 0 | 4 | 49 | 63 |
| mistralai/voxtral-mini-transcribe (STT roh) | Koordinaten.wav | 47.4 | 24 | 3 | 0 | 30 | 57 |
| mistralai/voxtral-mini-transcribe (STT roh) | Sturm Aufräumarbeiten.wav | 300.0 | 15 | 0 | 93 | 21 | 36 |
| mistralai/voxtral-mini-transcribe (STT roh) | Verkehrsunfall.wav | 36.7 | 11 | 3 | 4 | 35 | 49 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 0.0 | 0 | 0 | 0 | 26 | 26 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 29.5 | 9 | 4 | 0 | 31 | 44 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 15.9 | 8 | 0 | 2 | 55 | 63 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Koordinaten.wav | 43.9 | 21 | 4 | 0 | 32 | 57 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 38.9 | 10 | 0 | 4 | 26 | 36 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 22.4 | 5 | 2 | 4 | 42 | 49 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Ausrückemeldung.wav | 46.2 | 9 | 3 | 0 | 14 | 26 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Brandeinsatz.wav | 36.4 | 11 | 5 | 0 | 28 | 44 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Buchstabieren.wav | 34.5 | 9 | 0 | 1 | 20 | 29 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Hochwassereinsatz.wav | 20.6 | 11 | 0 | 2 | 52 | 63 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Koordinaten.wav | 49.1 | 27 | 0 | 1 | 30 | 57 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Sturm Aufräumarbeiten.wav | 36.1 | 9 | 1 | 3 | 26 | 36 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Verkehrsunfall.wav | 28.6 | 7 | 7 | 0 | 35 | 49 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 3.8 | 0 | 1 | 0 | 25 | 26 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 36.4 | 10 | 4 | 2 | 30 | 44 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 7.9 | 2 | 0 | 3 | 61 | 63 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Koordinaten.wav | 38.6 | 21 | 1 | 0 | 35 | 57 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 11.1 | 3 | 1 | 0 | 32 | 36 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 20.4 | 3 | 7 | 0 | 39 | 49 |
| openai/whisper-large-v3 (STT roh) | Ausrückemeldung.wav | 50.0 | 9 | 4 | 0 | 13 | 26 |
| openai/whisper-large-v3 (STT roh) | Brandeinsatz.wav | 36.4 | 11 | 5 | 0 | 28 | 44 |
| openai/whisper-large-v3 (STT roh) | Buchstabieren.wav | 24.1 | 6 | 0 | 1 | 23 | 29 |
| openai/whisper-large-v3 (STT roh) | Hochwassereinsatz.wav | 30.2 | 15 | 0 | 4 | 48 | 63 |
| openai/whisper-large-v3 (STT roh) | Koordinaten.wav | 45.6 | 25 | 1 | 0 | 31 | 57 |
| openai/whisper-large-v3 (STT roh) | Sturm Aufräumarbeiten.wav | 25.0 | 9 | 0 | 0 | 27 | 36 |
| openai/whisper-large-v3 (STT roh) | Verkehrsunfall.wav | 36.7 | 13 | 2 | 3 | 34 | 49 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 23.1 | 2 | 4 | 0 | 20 | 26 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 31.8 | 10 | 4 | 0 | 30 | 44 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 15.9 | 8 | 0 | 2 | 55 | 63 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Koordinaten.wav | 38.6 | 20 | 1 | 1 | 36 | 57 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 5.6 | 2 | 0 | 0 | 34 | 36 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 34.7 | 11 | 2 | 4 | 36 | 49 |


## Per-Datei-Kennzahlen – Modus: `radio`

| Modell | Audio | WER % | S | D | I | C | N |
|---|---|---|---|---|---|---|---|
| microsoft/mai-transcribe-1.5 (STT roh) | Ausrückemeldung.wav | 34.6 | 5 | 3 | 1 | 18 | 26 |
| microsoft/mai-transcribe-1.5 (STT roh) | Brandeinsatz.wav | 45.5 | 15 | 5 | 0 | 24 | 44 |
| microsoft/mai-transcribe-1.5 (STT roh) | Buchstabieren.wav | 31.0 | 8 | 0 | 1 | 21 | 29 |
| microsoft/mai-transcribe-1.5 (STT roh) | Hochwassereinsatz.wav | 25.0 | 14 | 0 | 2 | 50 | 64 |
| microsoft/mai-transcribe-1.5 (STT roh) | Koordinaten.wav | 14.3 | 8 | 1 | 0 | 54 | 63 |
| microsoft/mai-transcribe-1.5 (STT roh) | Sturm Aufräumarbeiten.wav | 27.8 | 9 | 0 | 1 | 27 | 36 |
| microsoft/mai-transcribe-1.5 (STT roh) | Verkehrsunfall.wav | 26.5 | 9 | 1 | 3 | 39 | 49 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 0.0 | 0 | 0 | 0 | 26 | 26 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 34.1 | 10 | 5 | 0 | 29 | 44 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 6.2 | 3 | 0 | 1 | 61 | 64 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Koordinaten.wav | 12.7 | 3 | 2 | 3 | 58 | 63 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 8.3 | 3 | 0 | 0 | 33 | 36 |
| microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 20.4 | 7 | 2 | 1 | 40 | 49 |
| mistralai/voxtral-mini-transcribe (STT roh) | Ausrückemeldung.wav | 42.3 | 7 | 4 | 0 | 15 | 26 |
| mistralai/voxtral-mini-transcribe (STT roh) | Brandeinsatz.wav | 34.1 | 9 | 6 | 0 | 29 | 44 |
| mistralai/voxtral-mini-transcribe (STT roh) | Buchstabieren.wav | 17.2 | 5 | 0 | 0 | 24 | 29 |
| mistralai/voxtral-mini-transcribe (STT roh) | Hochwassereinsatz.wav | 25.0 | 12 | 0 | 4 | 52 | 64 |
| mistralai/voxtral-mini-transcribe (STT roh) | Koordinaten.wav | 14.3 | 6 | 3 | 0 | 54 | 63 |
| mistralai/voxtral-mini-transcribe (STT roh) | Sturm Aufräumarbeiten.wav | 300.0 | 15 | 0 | 93 | 21 | 36 |
| mistralai/voxtral-mini-transcribe (STT roh) | Verkehrsunfall.wav | 36.7 | 11 | 3 | 4 | 35 | 49 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 0.0 | 0 | 0 | 0 | 26 | 26 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 29.5 | 9 | 4 | 0 | 31 | 44 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 12.5 | 6 | 0 | 2 | 58 | 64 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Koordinaten.wav | 11.1 | 3 | 4 | 0 | 56 | 63 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 38.9 | 10 | 0 | 4 | 26 | 36 |
| mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 22.4 | 5 | 2 | 4 | 42 | 49 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Ausrückemeldung.wav | 46.2 | 9 | 3 | 0 | 14 | 26 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Brandeinsatz.wav | 36.4 | 11 | 5 | 0 | 28 | 44 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Buchstabieren.wav | 34.5 | 9 | 0 | 1 | 20 | 29 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Hochwassereinsatz.wav | 20.3 | 11 | 0 | 2 | 53 | 64 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Koordinaten.wav | 15.9 | 9 | 0 | 1 | 54 | 63 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Sturm Aufräumarbeiten.wav | 36.1 | 9 | 1 | 3 | 26 | 36 |
| nvidia/parakeet-tdt-0.6b-v3 (STT roh) | Verkehrsunfall.wav | 28.6 | 7 | 7 | 0 | 35 | 49 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 3.8 | 0 | 1 | 0 | 25 | 26 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 36.4 | 10 | 4 | 2 | 30 | 44 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 7.8 | 2 | 0 | 3 | 62 | 64 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Koordinaten.wav | 6.3 | 3 | 1 | 0 | 59 | 63 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 11.1 | 3 | 1 | 0 | 32 | 36 |
| nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 20.4 | 3 | 7 | 0 | 39 | 49 |
| openai/whisper-large-v3 (STT roh) | Ausrückemeldung.wav | 46.2 | 8 | 4 | 0 | 14 | 26 |
| openai/whisper-large-v3 (STT roh) | Brandeinsatz.wav | 36.4 | 11 | 5 | 0 | 28 | 44 |
| openai/whisper-large-v3 (STT roh) | Buchstabieren.wav | 24.1 | 6 | 0 | 1 | 23 | 29 |
| openai/whisper-large-v3 (STT roh) | Hochwassereinsatz.wav | 26.6 | 13 | 0 | 4 | 51 | 64 |
| openai/whisper-large-v3 (STT roh) | Koordinaten.wav | 12.7 | 7 | 1 | 0 | 55 | 63 |
| openai/whisper-large-v3 (STT roh) | Sturm Aufräumarbeiten.wav | 25.0 | 9 | 0 | 0 | 27 | 36 |
| openai/whisper-large-v3 (STT roh) | Verkehrsunfall.wav | 38.8 | 13 | 2 | 4 | 34 | 49 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Ausrückemeldung.wav | 19.2 | 1 | 4 | 0 | 21 | 26 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Brandeinsatz.wav | 31.8 | 10 | 4 | 0 | 30 | 44 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Buchstabieren.wav | 6.9 | 2 | 0 | 0 | 27 | 29 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Hochwassereinsatz.wav | 12.5 | 6 | 0 | 2 | 58 | 64 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Koordinaten.wav | 7.9 | 3 | 1 | 1 | 59 | 63 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Sturm Aufräumarbeiten.wav | 5.6 | 2 | 0 | 0 | 34 | 36 |
| openai/whisper-large-v3 + deepseek/deepseek-v4-flash | Verkehrsunfall.wav | 36.7 | 11 | 2 | 5 | 36 | 49 |


## Fehleranalyse (Alignment)

_Legende:_ ~~truth~~→**hyp** = Substitution · ~~truth~~ = Auslassung · **+hyp+** = Einfügung. Modus: `radio`.


**microsoft/mai-transcribe-1.5 (STT roh) — alle Dateien**

- Ausrückemeldung.wav: ~~florian~~→**florenmilk** ~~melk~~ von ~~tank~~→**tankleben** ~~leiben~~ kommen hier **+würde+** ~~florian~~→**ein** ~~melk~~→**milk** kommen hier ~~tank~~→**tankleben** ~~leiben~~ rücken mit 9 mann zum einsatzort aus kommen hier florian melk verstanden ende

- Brandeinsatz.wav: ~~tank~~→**dank** ~~lehen~~→**lien** von ~~einsatzleitung~~→**ansas** ~~leiben~~→**lettung** ~~kommen~~→**leben** ~~hier~~ ~~tank~~ ~~lehen~~ kommen hier einsatzleitung ~~leiben~~→**leben** innenangriff ~~unter~~→**und** atemschutz durchführen kommen hier ~~tank~~→**tankleen** ~~lean~~ verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung leben lageupdate geben kommen ~~hier~~→**4** ~~tank~~→**tanklehnen** ~~lehn~~ brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leben** verstanden ende

- Buchstabieren.wav: ~~einsatzleitung~~→**einsatzsettung** ~~leiben~~→**leben** von pumpe ~~persenbeug~~→**piersenburg** kommen hier einsatzleitung ~~leiben~~→**leben** kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier **+einzelset+** ~~einsatzleitung~~→**und** ~~leiben~~→**leben** verstanden ende

- Hochwassereinsatz.wav: einsatzleitung ~~leiben~~→**leben** von pumpe ~~persenbeug~~→**persenburg** kommen hier **+ein+** ~~einsatzleitung~~→**versettung** ~~leiben~~→**leben** kommen hier pumpe ~~persenbeug~~→**persenbeik** meldung keller in der donaustraße 4 weiterhin stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier ~~einsatzleitung~~→**einzelsattungen** ~~leiben~~→**leben** verstanden ~~sandsäcke~~→**sunsitzke** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe ~~persenbeug~~→**persenburg** verstanden ~~wasserstand~~→**wasserstellend** steigt ~~weiterhin~~→**wetterhin** leicht **+beobachtet+** ~~beobachten~~→**in** lage kommen hier einsatzung ~~leiben~~→**bleiben** weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: ~~tank~~→**dank** ~~lehen~~→**liehen** von ~~einsatzleitung~~→**enzelsleitung** ~~leiben~~→**leben** kommen hier ~~tank~~→**tanklehren** ~~lehen~~ kommen ~~hier~~→**4** einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 nochmals 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier ~~tank~~→**dank** lehen verstanden kommen hier einsatzleitung ~~leiben~~→**leben** ende

- Sturm Aufräumarbeiten.wav: pumpe ~~persenbeug~~→**bersenbeug** von ~~einsatzleitung~~→**einverfettung** ~~leiben~~→**leben** kommen ~~here~~→**hier** pumpe ~~persenbeug~~→**peersenberg** kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**pumpe** ~~persenbeug~~→**bersenberg** verstanden beginnen mit den aufräumarbeiten kommen hier **+ein+** ~~einsatzleitung~~→**versettung** ~~leiben~~→**leben** verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**einzelhaltung** ~~leiben~~→**leben** von tank ~~lehen~~→**lihen** kommen hier einsatzleitung ~~leiben~~→**leben** kommen ~~hier~~→**geotank** ~~tank~~ lehen meldung verkehrsunfall auf b 3 eine person eingeklemmt rettung bereits verständigt kommen hier einsatzleitung ~~leiben~~→**leben** verstanden **+wert+** ~~weitere~~→**der** kräfte auf anfahrt absicherung durchführen kommen hier tank lehen unfallstelle abgesichert beginnen rettung kommen hier **+1+** **+als+** ~~einsatzleitung~~→**rettung** ~~leiben~~→**leben** verstanden ende


**microsoft/mai-transcribe-1.5 + deepseek/deepseek-v4-flash — alle Dateien**

- Ausrückemeldung.wav: florian melk von tank leiben kommen hier florian melk kommen hier tank leiben rücken mit 9 mann zum einsatzort aus kommen hier florian melk verstanden ende

- Brandeinsatz.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff ~~unter~~→**und** atemschutz durchführen kommen hier tank ~~lean~~→**leiben** verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**leiben** lageupdate geben kommen ~~hier~~ tank ~~lehn~~→**leiben** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leiben** verstanden ende

- Buchstabieren.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier einsatzleitung leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug meldung keller in der donaustraße 4 weiterhin stark überflutet pumpe im einsatz ~~benötigen~~→**benötigt** sandsäcke kommen hier einsatzleitung leiben verstanden sandsäcke sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe persenbeug verstanden wasserstand steigt weiterhin leicht beobachten **+die+** lage kommen hier ~~einsatzung~~→**einsatzleitung** leiben weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier tank ~~lehen~~→**leiben** kommen ~~hier~~ einsatzleitung leiben **+an+** **+tank+** **+leiben+** fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 ~~nochmals~~ 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier tank ~~lehen~~→**leiben** verstanden kommen hier einsatzleitung leiben ende

- Sturm Aufräumarbeiten.wav: pumpe persenbeug von einsatzleitung leiben kommen ~~here~~→**hier** pumpe persenbeug kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**pumpe** persenbeug verstanden beginnen mit den aufräumarbeiten kommen hier ~~einsatzleitung~~→**verstärkung** leiben verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**einzelhaltung** leiben von tank ~~lehen~~→**leiben** kommen hier einsatzleitung leiben kommen ~~hier~~ tank ~~lehen~~→**leiben** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen hier einsatzleitung leiben verstanden ~~weitere~~→**werde** kräfte auf anfahrt **+setzen+** absicherung durchführen kommen hier tank ~~lehen~~→**leiben** unfallstelle abgesichert ~~beginnen~~→**beginne** rettung kommen hier einsatzleitung leiben verstanden ende


**mistralai/voxtral-mini-transcribe (STT roh) — alle Dateien**

- Ausrückemeldung.wav: ~~florian~~→**fluorenmilk** ~~melk~~ von ~~tank~~→**tankleiben** ~~leiben~~ kommen ~~hier~~→**hierfür** ~~florian~~→**ein** ~~melk~~→**milch** kommen hier ~~tank~~→**tankleiben** ~~leiben~~ rücken mit 9 mann zum einsatzort ~~aus~~→**auskommen** ~~kommen~~ hier florian melk verstanden ende

- Brandeinsatz.wav: ~~tank~~→**kankerlien** ~~lehen~~ von einsatzleitung leiben kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff unter atemschutz durchführen kommen hier ~~tank~~→**tanklin** ~~lean~~ verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**läben** lageupdate geben kommen hier tank ~~lehn~~→**lean** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einfallsleitung** ~~lapen~~→**lappen** verstanden ende

- Buchstabieren.wav: ~~einsatzleitung~~→**anzeigungsleitung** leiben von pumpe ~~persenbeug~~→**piersenburg** kommen hier einsatzleitung leiben kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**bertha** emil richard kommen hier ~~einsatzleitung~~→**einzelzeitung** leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung ~~leiben~~→**leiden** von pumpe ~~persenbeug~~→**persenburg** kommen hier **+eine+** ~~einsatzleitung~~→**versetzung** ~~leiben~~→**leben** kommen hier pumpe ~~persenbeug~~→**persenberg** meldung keller in der donaustraße 4 **+wird+** ~~weiterhin~~→**dahin** stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier einsatzleitung leiben verstanden **+sunset+** ~~sandsäcke~~→**wir** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe ~~persenbeug~~→**persenberg** verstanden **+wasser+** ~~wasserstand~~→**steuernd** steigt weiterhin leicht ~~beobachten~~→**beobachtende** lage kommen hier ~~einsatzung~~→**einzelzeitung** leiben weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: ~~tank~~→**tanklihen** ~~lehen~~ von einsatzleitung ~~leiben~~→**leben** kommen hier ~~tank~~→**tankieren** ~~lehen~~ kommen hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 nochmals 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier ~~tank~~→**tanklehen** ~~lehen~~ verstanden kommen hier ~~einsatzleitung~~→**anzeigungsleitung** ~~leiben~~→**leben** ende

- Sturm Aufräumarbeiten.wav: ~~pumpe~~→**kumpel** ~~persenbeug~~→**persenborg** von ~~einsatzleitung~~→**einzelseitung** leiben kommen ~~here~~→**hier** pumpe ~~persenbeug~~→**piersenburg** kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier **+punkt+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** **+p+** ~~pump~~→**p** ~~persenbeug~~→**p** ~~verstanden~~→**p** ~~beginnen~~→**p** ~~mit~~→**p** ~~den~~→**p** ~~aufräumarbeiten~~→**p** ~~kommen~~→**p** hier ~~einsatzleitung~~→**einversetzung** ~~leiben~~→**leben** verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**anzursetzung** ~~leiben~~→**lörben** von ~~tank~~→**tanklihen** ~~lehen~~ kommen hier ~~einsatzleitung~~→**einsatzleitungen** ~~leiben~~→**leben** kommen ~~hier~~ tank ~~lehen~~→**liegen** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen hier **+einzelne+** ~~einsatzleitung~~→**leitung** leiben verstanden **+werte+** ~~weitere~~→**der** kräfte auf anfahrt absicherung durchführen kommen hier tank ~~lehen~~→**legen** unfallstelle abgesichert beginnen rettung kommen hier **+ernst+** **+haus+** ~~einsatzleitung~~→**rettung** leiben verstanden ende


**mistralai/voxtral-mini-transcribe + deepseek/deepseek-v4-flash — alle Dateien**

- Ausrückemeldung.wav: florian melk von tank leiben kommen hier florian melk kommen hier tank leiben rücken mit 9 mann zum einsatzort aus kommen hier florian melk verstanden ende

- Brandeinsatz.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff unter atemschutz durchführen kommen hier tank ~~lean~~→**leiben** verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**leiben** lageupdate geben kommen hier tank ~~lehn~~→**leiben** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leiben** verstanden ende

- Buchstabieren.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier einsatzleitung leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug meldung keller in der donaustraße 4 ~~weiterhin~~→**wird** stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier einsatzleitung leiben verstanden **+sunset+** ~~sandsäcke~~→**wir** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe persenbeug verstanden ~~wasserstand~~→**wasser** steigt weiterhin leicht **+beobachte+** ~~beobachten~~→**die** lage kommen hier ~~einsatzung~~→**einsatzleitung** leiben weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben ~~kommen~~ hier tank ~~lehen~~→**leiben** ~~kommen~~ hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 nochmals 2 1 0 und melden sie sich wenn sie angekommen sind ~~kommen~~ hier tank ~~lehen~~→**leiben** verstanden ~~kommen~~ hier einsatzleitung leiben ende

- Sturm Aufräumarbeiten.wav: ~~pumpe~~→**kommando** persenbeug von einsatzleitung leiben kommen ~~here~~→**hier** pumpe persenbeug kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen **+mayday+** **+mayday+** **+mayday+** hier **+ist+** ~~pump~~→**dl1abc** ~~persenbeug~~→**wir** ~~verstanden~~→**haben** ~~beginnen~~→**einen** ~~mit~~→**motorausfall** ~~den~~→**bitte** ~~aufräumarbeiten~~→**um** ~~kommen~~→**hilfe** hier einsatzleitung leiben verstanden ende

- Verkehrsunfall.wav: einsatzleitung leiben von tank ~~lehen~~→**leiben** kommen hier einsatzleitung leiben kommen ~~hier~~ tank ~~lehen~~→**leiben** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen hier einsatzleitung leiben verstanden **+warte+** **+auf+** ~~weitere~~→**die** kräfte auf anfahrt absicherung durchführen kommen hier tank ~~lehen~~→**leiben** unfallstelle abgesichert beginnen **+mit+** **+der+** rettung kommen hier einsatzleitung leiben verstanden ende


**nvidia/parakeet-tdt-0.6b-v3 (STT roh) — alle Dateien**

- Ausrückemeldung.wav: ~~florian~~→**florin** ~~melk~~→**milk** ~~von~~→**from** tank ~~leiben~~→**lab** ~~kommen~~→**hierfür** ~~hier~~→**ein** ~~florian~~→**milk** ~~melk~~ kommen hier ~~tank~~→**tankleben** ~~leiben~~ rücken mit 9 mann zum einsatzort ~~aus~~→**auskommen** ~~kommen~~ hier florian melk verstanden ende

- Brandeinsatz.wav: ~~tank~~→**dank** ~~lehen~~→**liegen** von einsatzleitung ~~leiben~~→**leben** kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung ~~leiben~~→**leben** innenangriff unter atemschutz durchführen kommen hier ~~tank~~→**tanklein** ~~lean~~ verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung leben lageupdate geben kommen hier tank ~~lehn~~→**lean** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leben** verstanden ende

- Buchstabieren.wav: **+answer+** ~~einsatzleitung~~→**zeitung** ~~leiben~~→**leben** von pumpe ~~persenbeug~~→**piersenborg** ~~kommen~~→**common** hier einsatzleitung ~~leiben~~→**leben** kommen hier pumpe ~~persenbeug~~→**persenborg** einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier ~~einsatzleitung~~→**einzelseitung** leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung leiben von pumpe ~~persenbeug~~→**persenberg** kommen hier **+in+** **+der+** ~~einsatzleitung~~→**settung** ~~leiben~~→**leben** kommen hier pumpe ~~persenbeug~~→**persenbeig** meldung keller in der donaustraße 4 weiterhin stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier ~~einsatzleitung~~→**einsatzleitungen** leiben verstanden ~~sandsäcke~~→**sansizkiss** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe ~~persenbeug~~→**persenberg** verstanden ~~wasserstand~~→**wassersteuernd** steigt weiterhin leicht ~~beobachten~~→**beobachteten** lage kommen hier einsatzung ~~leiben~~→**bleiben** weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: tank ~~lehen~~→**liehen** von **+ansel+** ~~einsatzleitung~~→**settung** ~~leiben~~→**leben** ~~kommen~~→**common** ~~hier~~→**here** tank ~~lehen~~→**leon** ~~kommen~~→**common** hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 nochmals 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier tank lehen verstanden kommen hier ~~einsatzleitung~~→**einsatzung** ~~leiben~~→**leben** ende

- Sturm Aufräumarbeiten.wav: pumpe ~~persenbeug~~→**persenborg** von **+einsatz+** ~~einsatzleitung~~→**zeitung** ~~leiben~~→**leben** kommen here pumpe ~~persenbeug~~→**piersenberg** ~~kommen~~→**common** hier einsatzleitung ~~leiben~~→**läben** befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**persenberg** ~~persenbeug~~ verstanden beginnen mit den aufräumarbeiten kommen hier **+1+** **+zur+** ~~einsatzleitung~~→**zeitung** ~~leiben~~→**läben** verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**here** ~~leiben~~ ~~von~~ ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung ~~leiben~~→**leben** kommen hier tank ~~lehen~~→**liehen** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen hier ~~einsatzleitung~~→**einzelseitung** ~~leiben~~→**läben** verstanden weitere kräfte auf anfahrt absicherung durchführen kommen hier tank lehen unfallstelle abgesichert beginnen rettung kommen hier einsatzleitung ~~leiben~~→**läben** verstanden ende


**nvidia/parakeet-tdt-0.6b-v3 + deepseek/deepseek-v4-flash — alle Dateien**

- Ausrückemeldung.wav: florian melk von tank leiben ~~kommen~~ hier florian melk kommen hier tank leiben rücken mit 9 mann zum einsatzort aus kommen hier florian melk verstanden ende

- Brandeinsatz.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff unter atemschutz durchführen kommen hier tank ~~lean~~→**leiben** verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**leiben** ~~lageupdate~~→**wir** geben **+ein+** **+lageupdate+** kommen hier tank ~~lehn~~→**leiben** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leiben** verstanden ende

- Buchstabieren.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier einsatzleitung leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug meldung keller in der donaustraße 4 weiterhin stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier einsatzleitung leiben verstanden sandsäcke sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe persenbeug verstanden wasserstand steigt weiterhin leicht beobachten **+die+** lage kommen hier ~~einsatzung~~→**einsatzleitung** leiben **+bleiben+** **+sie+** weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier tank ~~lehen~~→**leiben** kommen hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 ~~nochmals~~ 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier tank ~~lehen~~→**leiben** verstanden kommen hier einsatzleitung leiben ende

- Sturm Aufräumarbeiten.wav: pumpe persenbeug von einsatzleitung leiben kommen ~~here~~→**hier** pumpe persenbeug kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**pumpe** persenbeug verstanden ~~beginnen~~→**beginn** mit ~~den~~ aufräumarbeiten kommen hier einsatzleitung leiben verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~ ~~leiben~~ ~~von~~ ~~tank~~ ~~lehen~~ ~~kommen~~ hier einsatzleitung leiben kommen hier tank ~~lehen~~→**leiben** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen hier einsatzleitung leiben verstanden weitere kräfte auf anfahrt absicherung durchführen kommen hier tank lehen unfallstelle abgesichert ~~beginnen~~→**beginne** rettung kommen hier einsatzleitung leiben verstanden ende


**openai/whisper-large-v3 (STT roh) — alle Dateien**

- Ausrückemeldung.wav: ~~florian~~→**chlorenmilch** ~~melk~~ von ~~tank~~→**tankläben** ~~leiben~~ kommen ~~hier~~→**hierfür** ~~florian~~→**ein** ~~melk~~→**milk** kommen hier ~~tank~~→**tankleiben** ~~leiben~~ rücken mit 9 mann zum einsatzort ~~aus~~→**auskommen** ~~kommen~~ hier florian ~~melk~~→**mölk** verstanden ende

- Brandeinsatz.wav: ~~tank~~→**kann** ~~lehen~~→**klien** von einsatzleitung ~~leiben~~→**leib** kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff unter atemschutz durchführen kommen hier ~~tank~~→**tanklin** ~~lean~~ verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**läppen** lageupdate geben kommen hier tank ~~lehn~~→**clean** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einzelseitung** ~~lapen~~→**leben** verstanden ende

- Buchstabieren.wav: ~~einsatzleitung~~→**einfassertum** leiben von pumpe ~~persenbeug~~→**piersenburg** kommen hier einsatzleitung ~~leiben~~→**leben** kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**bertha** emil richard kommen hier **+einzelseit+** ~~einsatzleitung~~→**und** leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung ~~leiben~~→**leiden** von pumpe ~~persenbeug~~→**persenburg** kommen hier **+ein+** ~~einsatzleitung~~→**versetzung** ~~leiben~~→**leben** kommen hier pumpe ~~persenbeug~~→**persenberg** meldung keller in der donaustraße 4 **+wird+** ~~weiterhin~~→**dahin** stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier einsatzleitung leiben verstanden **+sunset+** ~~sandsäcke~~→**wir** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe ~~persenbeug~~→**pesenberg** verstanden **+wasser+** ~~wasserstand~~→**steuernd** steigt weiterhin leicht ~~beobachten~~→**beobachtete** lage kommen hier ~~einsatzung~~→**einzelseite** ~~leiben~~→**unleiben** weiter so vorgehen und ~~lageänderungen~~→**lageränderung** sofort melden ende

- Koordinaten.wav: ~~tank~~→**tankliehen** ~~lehen~~ von ~~einsatzleitung~~→**einzelseitungen** ~~leiben~~→**leben** kommen hier ~~tank~~→**kann** ~~lehen~~→**klären** kommen hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 nochmals 2 1 0 und melden sie sich wenn sie angekommen sind kommen hier tank lehen verstanden kommen hier ~~einsatzleitung~~→**einzelseitungen** ~~leiben~~→**leben** ende

- Sturm Aufräumarbeiten.wav: pumpe ~~persenbeug~~→**piersenburg** von ~~einsatzleitung~~→**einzelzeitung** ~~leiben~~→**leibn** kommen ~~here~~→**hier** pumpe ~~persenbeug~~→**piersenburg** kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**pumpe** ~~persenbeug~~→**piersenberg** verstanden beginnen mit den aufräumarbeiten kommen hier ~~einsatzleitung~~→**einzelseitungen** ~~leiben~~→**leben** verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**kanzlerzeitung** ~~leiben~~→**löwen** von tank ~~lehen~~→**lihen** kommen hier einsatzleitung ~~leiben~~→**leben** kommen ~~hier~~→**geotank** ~~tank~~→**lihen** ~~lehen~~ meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen ~~hier~~→**eu** einsatzleitung ~~leiben~~→**leibn** verstanden **+werte+** ~~weitere~~→**der** kräfte auf anfahrt absicherung durchführen kommen hier tank ~~lehen~~→**lean** unfallstelle abgesichert beginnen rettung kommen hier **+ernst+** **+aus+** **+rettung+** ~~einsatzleitung~~→**1** ~~leiben~~→**1** verstanden ende


**openai/whisper-large-v3 + deepseek/deepseek-v4-flash — alle Dateien**

- Ausrückemeldung.wav: florian melk von tank leiben kommen hier ~~florian~~ ~~melk~~ ~~kommen~~ ~~hier~~ tank leiben ~~rücken~~→**rücke** mit 9 mann zum einsatzort aus kommen hier florian melk verstanden ende

- Brandeinsatz.wav: ~~tank~~→**kann** ~~lehen~~→**klien** von einsatzleitung leiben kommen hier ~~tank~~ ~~lehen~~ ~~kommen~~ ~~hier~~ einsatzleitung leiben innenangriff unter atemschutz durchführen kommen hier tank ~~lean~~→**leiben** verstanden trupp geht vor ~~common~~→**kommen** hier einsatzleitung ~~leben~~→**leiben** lageupdate geben kommen hier tank ~~lehn~~→**leiben** brand unter kontrolle ~~common~~→**kommen** ~~here~~→**hier** ~~answered~~→**einsatzleitung** ~~lapen~~→**leiben** verstanden ende

- Buchstabieren.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug einsatzort firma huber ich buchstabiere ~~henrich~~→**heinrich** ulrich ~~beta~~→**berta** emil richard kommen hier einsatzleitung leiben verstanden ende

- Hochwassereinsatz.wav: einsatzleitung leiben von pumpe persenbeug kommen hier einsatzleitung leiben kommen hier pumpe persenbeug meldung keller in der donaustraße 4 ~~weiterhin~~→**wird** stark überflutet pumpe im einsatz benötigen sandsäcke kommen hier einsatzleitung leiben verstanden **+sunset+** ~~sandsäcke~~→**wir** sind unterwegs eintreffen in etwa 1 0 minuten kommen hier pumpe persenbeug verstanden **+wasser+** ~~wasserstand~~→**steigend** steigt weiterhin leicht ~~beobachten~~→**beobachte** lage kommen hier ~~einsatzung~~→**einsatzleitung** leiben weiter so vorgehen und ~~lageänderungen~~→**lageänderung** sofort melden ende

- Koordinaten.wav: tank ~~lehen~~→**leiben** von einsatzleitung leiben kommen hier tank ~~lehen~~→**leiben** kommen hier einsatzleitung leiben fahren sie zu den koordinaten 4 8 1 3 2 5 1 5 2 2 1 0 ich wiederhole 4 8 1 3 2 5 1 5 2 **+1+** nochmals ~~2~~ 1 0 und melden sie sich wenn sie angekommen sind kommen hier tank ~~lehen~~→**leiben** verstanden kommen hier einsatzleitung leiben ende

- Sturm Aufräumarbeiten.wav: pumpe persenbeug von einsatzleitung leiben kommen ~~here~~→**hier** pumpe persenbeug kommen hier einsatzleitung leiben befehl baum über straße entfernen und verkehr umleiten kommen hier ~~pump~~→**pumpe** persenbeug verstanden beginnen mit den aufräumarbeiten kommen hier einsatzleitung leiben verstanden ende

- Verkehrsunfall.wav: ~~einsatzleitung~~→**kanzlerzeitung** ~~leiben~~→**löwen** von tank ~~lehen~~→**leiben** kommen hier einsatzleitung leiben kommen **+tank+** **+leiben+** ~~hier~~→**an** ~~tank~~→**kanzlerzeitung** ~~lehen~~→**löwen** meldung verkehrsunfall auf ~~b~~→**b3** ~~3~~ eine person eingeklemmt rettung bereits verständigt kommen ~~hier~~ einsatzleitung leiben verstanden **+warte+** ~~weitere~~→**auf** kräfte auf anfahrt **+kommen+** absicherung durchführen kommen hier tank ~~lehen~~→**leiben** unfallstelle abgesichert beginnen rettung kommen hier **+rettung+** ~~einsatzleitung~~→**1** ~~leiben~~→**1** verstanden ende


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

**STT roh vs. STT + LLM:** Enthält eine Hypothese-Datei sowohl die rohe
STT-Ausgabe (`text_raw`) als auch eine LLM-korrigierte Fassung (`text`), werden
beide als getrennte „Modelle" ausgewertet (`… (STT roh)` bzw. `… + <llm>`). So
ist direkt ablesbar, wie viel die LLM-Nachbearbeitung verbessert (oder
verschlechtert).

**Effizienz:** Sofern in den Daten vorhanden, werden je Modell die summierte
Laufzeit und die Kosten ausgewiesen sowie der **Real-Time-Factor (RTF)** =
Laufzeit / Audiodauer (kleiner = schneller als Echtzeit). Bei der korrigierten
Fassung umfassen Laufzeit/Kosten beide Stufen (STT + LLM), bei der rohen Fassung
nur den STT-Anteil.
