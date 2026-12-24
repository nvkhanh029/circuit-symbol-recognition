# Project Direction

| | |
|---|---|
| **Project** | Automatic Shape Recognition in a Personal Note App |
| **Course** | Group Project, University of Science and Technology of Hanoi (USTH) |
| **Team** | Six members |
| **Status** | Direction accepted by the supervisor |
| **Deadline** | Report: 13 January 2027; defense: 20 January 2027 |

## 1. Purpose

This document states the agreed direction of the project: the problem, the scope, the data, the method and the deliverables. It is the common reference for all team members. Details of individual parts are given in the related documents listed in Section 11.

## 2. Problem Statement

The project builds a recognition feature for a personal note app. When a user draws a physics circuit symbol by hand on the screen, the app recognizes which symbol it is and replaces the hand drawing with a clean symbol.

The input is the strokes drawn on the screen (the points of each stroke, in order, with their times), not a photo or a scanned image of paper.

## 3. Deliverables

| Deliverable | Description |
|---|---|
| Recognition model | The main focus of the project: the recognition methods and their evaluation. |
| Demo app | A native Android note app (Kotlin) whose main purpose is to show the recognition feature. No second platform is planned. |
| Report | 15–25 pages, in English. It covers the recognition model. Its structure follows the report template of the Deep Learning course. |
| Defense slides | In English. The project is defended in the same way as a graduation project. |

Progress is reported to the supervisor in regular meetings.

## 4. Scope

### 4.1 In Scope

- One drawing is one symbol, with short wire stubs on both sides.
- All symbols are drawn horizontally.
- The recognizer outputs one label from a fixed set of 11 symbols.
- The canvas of the note app also contains other ink (handwriting and wires). The app decides which strokes form one symbol before recognition (Section 6).

| Label | Symbol |
|---|---|
| `cell` | Cell |
| `battery` | Battery |
| `lamp` | Light bulb |
| `switch_open` | Open switch |
| `switch_closed` | Closed switch |
| `resistor` | Resistor |
| `resistor_variable` | Variable resistor |
| `ammeter` | Ammeter |
| `voltmeter` | Voltmeter |
| `capacitor` | Capacitor |
| `diode` | Diode |

The drawing style of each symbol is defined in `docs/dataset-definition.md`, section 2.

### 4.2 Out of Scope (First Version)

- Symbols drawn in other orientations (vertical or rotated). This is stated as a limitation in the report.
- Symbols outside the set above, including the fuse.
- Recognizing a whole circuit at once. Symbols are recognized one at a time.

## 5. Data

- **Source:** the team's own dataset. Public datasets are not used in the first version, because the sets checked contain images only, not strokes.
- **Collection tool:** a web page hosted on GitHub Pages and used on any device: https://nvkhanh029.github.io/circuit-symbol-collector/
- **Amount:** each person draws every symbol 30 times, in two rounds of 15.
- **People:** the six team members (P1–P6) and one outside person (P7), who is a test person only. In total, 1,980 drawings from the team and 2,310 with P7.
- **Devices:** five device pairs (tablet + pen, tablet + finger, laptop + finger, phone + finger, laptop + mouse). Each person uses one pair per round.
- **Privacy:** data files use person codes only, never real names. Data files are kept in the team's private storage and are never placed in a public repository.
- **Input-mode test set:** a separate, smaller set drawn in the scene mode of the collection page, used to test how the app groups strokes on a canvas with other ink.

Details: `docs/dataset-definition.md` and `docs/collection-page-requirements.md`.

## 6. Input Mode

- **Main mode: draw then hold.** The user draws a symbol and holds the pen or finger still at the end of the last stroke.
- **Second mode and backup: lasso.** The user circles the strokes of one symbol.

In both modes, the recognizer receives one group of strokes and returns one label, so the input mode does not change the recognition method.

Details: `docs/input-mode.md`.

## 7. Recognition Method

Two methods are built and compared.

| Role | Method | Status |
|---|---|---|
| Baseline | $P point-cloud recognizer (template matching on strokes, no training) | Selected |
| Comparison | SVM (support vector machine) on IDM feature images computed from the strokes, built with scikit-learn | Selected |

- **$P implementation:** a Python port of the official $P JavaScript code, which is distributed under the New BSD licence. The licence notice is kept in `src/dollar_p.py`, and the report cites the $P paper: Vatavu, Anthony and Wobbrock, "Gestures as Point Clouds: A $P Recognizer for User Interface Prototypes", ICMI 2012.
- **SVM features:** the IDM feature images of Ouyang and Davis, "A Visual Approach to Sketched Symbol Recognition", IJCAI 2009. The strokes are resampled and normalized; every point gets four orientation values (0°, 45°, 90° and 135°) and one endpoint value; these values are drawn onto five grids, smoothed and reduced to five 12 × 12 images, giving 720 values per drawing. The SVM settings (C and gamma) and the blur size are chosen only from the training people P1–P5, with leave-one-person-out.
- **No pre-trained model is used.** Both methods use only the team's own data.

Details of the baseline: `docs/baseline-model.md`. Details of the trained classifier: `docs/trained-classifier.md`.

## 8. Evaluation

- The drawings of the test people are used only for testing, never for training.
- Test people: P6, a team member chosen after round 1 by a fixed rule and a coin flip, plus P7. If P7 does not finish, only P6 is used.
- Training data: the other five team members, P1–P5 (1,650 drawings before cleaning, 150 per symbol).
- Test data: 330 drawings per test person (30 per symbol), before cleaning.
- Data cleaning removes 15 of the 2,310 drawings (0.6%), only those that are not a real try at the label. The rules are the same for training and test people.
- The final test on P6 and P7 is run once per method, after its settings are fixed. Results are reported per test person and for all test people together.
- Leave-one-person-out results on P1–P5 are also reported for both methods, as validation results, because they are used to choose the settings.

Details: `docs/dataset-definition.md`, sections 6 (test rule) and 8 (data cleaning).

## 9. Technology and Repositories

| Part | Technology | Repository |
|---|---|---|
| Collection page | HTML, CSS and JavaScript on GitHub Pages; progress tracking through Google Apps Script | `nvkhanh029/circuit-symbol-collector` (public) |
| Recognition code | Python 3.11 or newer | `nvkhanh029/circuit-symbol-recognition` (public) |
| Demo app | Native Android: Kotlin and Jetpack Compose, Android 8.0 or newer | `ngochai0512/NoteCraft` (public) |

- All three repositories are public. Data files, the list of person codes and real names are never committed.
- Commit messages follow the format `type(scope): summary`, where the type is `feat` (new or changed feature), `docs` (documentation only) or `chore` (other upkeep), and the scope names the part changed.

## 10. Main Risks

- **Look-alike symbols.** Cell, battery and capacitor are all parallel lines; ammeter, voltmeter and lamp are all circles; resistor and variable resistor differ only by an arrow. These pairs are the most likely to be confused.
- **Small details.** The letters in the circles and the dots of the switches are small. Dots drawn with a finger can become tiny marks, so `switch_closed` can look almost like a straight line.
- **New writers.** Accuracy on people who are not in the training data is expected to be lower than on known people, so it must be measured, not assumed.
- **Schedule.** Training, evaluation, the recognition feature in the demo app and the report must be finished before the report deadline of 13 January 2027.

## 11. Related Documents

- `docs/dataset-definition.md`: symbols, drawing guide, data sources, device plan, saved fields, test rule and data cleaning.
- `docs/collection-page-requirements.md`: what the collection web page must do.
- `docs/input-mode.md`: how the app groups strokes into one symbol.
- `docs/baseline-model.md`: the $P baseline: how it works, fixed rules, tasks, experiments and checks.
- `docs/trained-classifier.md`: the SVM on IDM feature images: how the features work, fixed settings with their reasons, tasks, experiments and checks.

## 12. Open Points

The following points are not decided yet and must not be assumed.

- Whether landmark features (endpoints, junctions, corners, counts and ratios) are added to the IDM features.
- How complete the demo app must be.
- Whether stylus or finger is the main drawing method.