# circuit-symbol-recognition

Recognition code for the Group Project "Automatic shape recognition in a personal note app". The goal is to recognize 11 hand-drawn circuit symbols from the strokes drawn on a screen.

The drawings are collected with the page in [circuit-symbol-collector](https://github.com/nvkhanh029/circuit-symbol-collector).

## Data is never stored here

Drawing files (JSON, PNG), the list of person codes and real names never go in. The data lives in local folder **outside** this repository.

## Requirements

- Python 3.11 or newer.
- Packages: listed in `requirements.txt` (none yet).

## Files

| File | Purpose |
|---|---|
| `src/load_data.py` | Read the JSON files from the collection page and check the data. |
| `src/dollar_p.py` | The $P recognizer (the baseline): a Python port of the official $P JavaScript code (New BSD licence). |
| `src/evaluate.py` | Measure the accuracy of a recognizer. The evaluation method is not decided yet. |

## Credits

$P: Vatavu, R.-D., Anthony, L. and Wobbrock, J.O. (2012). Gestures as point clouds: A $P recognizer for user interface prototypes. ICMI 2012. Official code: https://depts.washington.edu/acelab/proj/dollar/pdollar.html. `src/dollar_p.py` keeps the licence notice of the original code.

## Status

Scaffold only. No code yet.
