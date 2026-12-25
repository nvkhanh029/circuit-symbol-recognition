# circuit-symbol-recognition

Recognition code for the Group Project "Automatic shape recognition in a personal note app". The goal is to recognize 11 hand-drawn circuit symbols from the strokes drawn on a screen.

The drawings are collected with the page in [circuit-symbol-collector](https://github.com/nvkhanh029/circuit-symbol-collector).

## Data is never stored here

This repository is public. Drawing files (JSON, PNG), the list of person codes and real names never go in.

Each member keeps the data in a folder named `data/` inside their local copy of this repository. `.gitignore` blocks `data/` and every `*.json` file, so Git does not commit them.

Setup:
1. Clone the repository and create the folder `data/` in it.
2. Copy the JSON files of the main collection (for example `P3_main_r1_2026-11-20.json`) from the team's private Google Drive folder into `data/`.
3. Before your first commit, run `git status`: no file from `data/` may appear in the list.

Rules:
- Commit with Git from your local copy. Never upload files or folders through the GitHub website.
- Never use `git add -f` (it adds files that `.gitignore` blocks).
- A file pushed to a public repository stays in its history even after it is deleted. If a data file is ever pushed, tell the team lead at once.

## Requirements

- Python 3.11 or newer.
- Packages: listed in `requirements.txt`. Install them with `python -m pip install -r requirements.txt`.
- The code is written as Python scripts in `src/`. Notebooks (`.ipynb`) are not used.

## Files

| File | Purpose |
|---|---|
| `src/load_data.py` | Read the JSON files from the collection page and apply the data cleaning. Run `python src/load_data.py` from the repository folder to see a summary. |
| `src/dollar_p.py` | The $P recognizer (the baseline): a Python port of the official $P JavaScript code (New BSD licence). |
| `src/evaluate.py` | Measure the accuracy of a recognizer: accuracy per test person, confusion matrix and list of wrong drawings. |
| `src/compare_dollar_p.py` | Check the Python port of $P against the official JavaScript code (needs Node.js). |
| `src/baseline_experiments.py` | Run the baseline experiments (taps, speed, number of points) on the training people P1–P5. |
| `src/idm_features.py` | Compute the 720 IDM feature values of one drawing, used by the SVM. |
| `src/check_idm.py` | Check the IDM features on three hand-made drawings and report the standard deviations of the training drawings. |
| `src/svm_idm.py` | The SVM recognizer on the IDM features, with its check on P5 (real and shuffled labels). |

## Credits

$P: Vatavu, R.-D., Anthony, L. and Wobbrock, J.O. (2012). Gestures as point clouds: A $P recognizer for user interface prototypes. ICMI 2012. Official code: https://depts.washington.edu/acelab/proj/dollar/pdollar.html. `src/dollar_p.py` keeps the licence notice of the original code.
