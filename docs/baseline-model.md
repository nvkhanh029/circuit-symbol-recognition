# Baseline Model: $P Point-Cloud Recognizer

## 1. Goal

The baseline recognizes one hand-drawn symbol by comparing it with stored drawings (templates) and returning the label of the closest one. It uses the $P point-cloud recognizer and needs no training. Its results are the reference that the trained classifier is compared against. The demo app does not use $P.

Paper: Vatavu, Anthony and Wobbrock, "Gestures as Point Clouds: A $P Recognizer for User Interface Prototypes", ICMI 2012. https://faculty.washington.edu/wobbrock/pubs/icmi-12.pdf

Official page and code: https://depts.washington.edu/acelab/proj/dollar/pdollar.html

## 2. How $P Works

1. All points of all strokes of a drawing are taken together. Each point keeps the number of its stroke.
2. The points are resampled to a fixed number of points, evenly spaced along the ink. Distance is measured only between points of the same stroke.
3. The points are scaled to a standard size (the shape is kept) and moved so that their centre is at (0, 0).
4. The drawing is compared with every template. Each point is matched to the nearest unused template point, and the distances are added up with weights. This is repeated from several starting points and in both directions, and the smallest sum is kept.
5. The template with the smallest distance gives the label. The score returned is 1 divided by that distance (at most 1).

$P ignores the number, order and direction of strokes. It is not rotation-invariant, which fits the project because all symbols are drawn horizontally. It always returns the closest label; it has no "unknown" result.

## 3. Fixed Rules

These rules are decided. Do not change them.

- **Algorithm:** $P exactly as in the official JavaScript code. No changes or improvements in the port. Any later change is made as a separate, named option.
- **Language:** Python 3.11 or newer. All code is Python scripts in `src/`; notebooks are not used. `src/dollar_p.py` uses only the Python standard library.
- **Licence:** the official code is distributed under the New BSD licence. The copyright notice, conditions and disclaimer at the top of the official `pdollar.js` are copied exactly to the top of `src/dollar_p.py`.
- **Data:** each member keeps the JSON data files in the `data/` folder of their local copy of the repository; Git ignores this folder. Drawings are loaded only through `src/load_data.py`, which applies the data cleaning in `docs/dataset-definition.md`, section 8. JSON data files are never read directly and never committed.
- **Templates:** all cleaned drawings of the training people P1–P5 (1,637 drawings).
- **Test people:** P6 (330 drawings) and P7 (328 drawings). Their drawings are never used as templates and never used to choose a setting.
- **Number of points for the final test:** 64. On the training people (E3), 64 points give a higher mean accuracy than 32 (82.8% against 82.0%) and a better result for the weakest person (78.2% against 73.9%). The trained classifier is therefore compared with the stronger baseline. 96 points was not run, because one full run was estimated at about 6 hours.
- **Taps:** no special handling. Taps are often lost in resampling (21 of 25 at 32 points), but only 17 of the 1,637 training drawings contain one. This is stated as a limitation in the report.
- **Reported results:** the final test on P6 and P7 with 64 points, and the leave-one-person-out results on P1–P5 with 32 and 64 points, with their times. The results on P1–P5 are called validation results, because they were used to choose the settings.
- **Input used:** x, y and the stroke number of each point. Time and device are not used.
- **Commits:** messages follow `type(scope): summary`, as in `docs/project-direction.md`, section 9.

## 4. Tasks

### B1. Port $P to Python

- **File:** `src/dollar_p.py`.
- **Work:** translate the official `pdollar.js` function by function: `Point`, `PointCloud`, `Result`, `PDollarRecognizer` (`Recognize`, `AddGesture`), `GreedyCloudMatch`, `CloudDistance`, `Resample`, `Scale`, `TranslateTo`, `Centroid`, `PathLength`, `Distance`. The 16 example gestures of the official file are not needed. The number of points is a parameter (default 32, as in the official code).
- **Check:** a comparison script runs the official `pdollar.js`, unchanged, in Node.js, and the Python port on the same input. Templates: 5 drawings per symbol from P1 (55 templates). Inputs: 30 fixed drawings from P2, at least 2 per symbol.
- **Done when:** both versions give the same label for all 30 inputs, and every score differs by less than 0.000001.
- **Hand in:** `src/dollar_p.py`, the comparison script, and its output.

### B2. Evaluation script

- **File:** `src/evaluate.py`.
- **Work:** the script works with any recognizer that has two steps: *fit* (receives the training drawings) and *predict* (receives one drawing, returns a label and a score). The SVM will use the same script later. The training people and the test people are given as arguments, so that other splits can be run without changing the code.
- **Output:**
  - accuracy per test person and for all test people together (correct / total and %);
  - an 11 × 11 confusion matrix (rows: true label, columns: predicted label), printed and saved as CSV;
  - a list of wrong drawings: id, true label, predicted label, score.
- **Check:** run it with a dummy recognizer that always answers `cell`, trained on P1–P5 and tested on P6 and P7.
- **Done when:** the dummy gives 30 / 330 for P6, 30 / 328 for P7 and 60 / 658 together; all counts are in the `cell` column; the matrix adds up to 658.
- **Hand in:** `src/evaluate.py` and the output of the check.

### B3. Experiments on the training people

These experiments use only P1–P5. Where accuracy is needed, use leave-one-person-out over P1–P5: each of the 5 people is tested in turn, with the other 4 as templates. Run them in this order, and fill in the tables.

**E1. Taps.** A tap is a stroke whose ink has no length (all its points are at one place), for example a switch dot drawn with one touch. Count the taps in the training drawings, and check whether at least one resampled point (32 points) comes from each tap.

| Label | Drawings with a tap | Taps | Taps with at least one resampled point |
|---|---|---|---|

**E2. Speed.** Average time of one recognition with all 1,637 templates, for 32, 64 and 96 points. Measure at least 50 recognitions. Give the laptop's CPU and RAM.

| Points | Average time per recognition (s) | Estimated time of one full E3 run |
|---|---|---|

**E3. Number of points.** Leave-one-person-out accuracy for 32, 64 and 96 points. If one run of 96 points is estimated in E2 at more than 2 hours, stop and report before running it.

| Points | P1 | P2 | P3 | P4 | P5 | Mean | Min |
|---|---|---|---|---|---|---|---|

For each setting, also hand in the pooled confusion matrix of the 5 folds.

- **Hand in:** the three filled tables, the confusion matrices, and the script used.

### B4. Final test

Use 64 points and no special handling of taps (section 3). Train on P1–P5 with all 1,637 templates and test once on P6 and P7 with `src/evaluate.py`. The test is not repeated with other settings.

- **Hand in:** the full output of `src/evaluate.py`.

## 5. What to Hand In for Every Task

- The code, committed with a message in the project format.
- The check output or the filled tables.
- A short note (5–10 sentences) in your own words: what the code does, step by step, and one problem you met. Each member must be able to explain their part at the defense.

## 6. Risks

- **Look-alike symbols:** ammeter, voltmeter and lamp differ only by a small letter or cross inside the circle; cell, battery and capacitor differ by the number and length of lines; the resistor and variable resistor differ by a thin arrow. These small parts get few of the resampled points.
- **Taps:** a tap has no length, so resampling may place no point on it, and a closed switch may look like a plain line.
- **Wire stubs:** stubs of different lengths change the size of the symbol body after scaling.
- **Speed:** time grows quickly with the number of points and the number of templates.
- **No rejection:** a scribble that is not a symbol still gets a symbol label.
