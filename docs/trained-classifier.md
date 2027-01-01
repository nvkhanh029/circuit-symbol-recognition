# Trained Classifier: SVM on IDM Feature Images

## 1. Goal

The trained classifier turns each drawing into 720 numbers (IDM feature images) and uses a support vector machine (SVM) to choose one of the 11 labels. It is compared with the $P baseline (`docs/baseline-model.md`) on the same data, the same split and the same evaluation script.

Paper: Ouyang and Davis, "A Visual Approach to Sketched Symbol Recognition", IJCAI 2009. https://people.csail.mit.edu/ouyang/papers/Ouyang2009IJCAI.pdf

## 2. How the IDM Features Work

1. **Resample.** Every stroke is resampled so that its points are evenly spaced along the ink.
2. **Normalize.** The drawing is moved so that its centre of mass (the mean of all resampled points) is at (0, 0). Then x is divided by the standard deviation of x, and y by the standard deviation of y.
3. **Point values.** Every point gets five values between 0 and 1:
   - four orientation values, for the reference angles 0°, 45°, 90° and 135°: 1 when the stroke direction at the point equals the reference angle, falling linearly to 0 when it differs by 45° or more;
   - one endpoint value: 1 for the first and the last point of each stroke, 0 otherwise.
4. **Five grids.** Each of the five values is drawn onto its own 24 × 24 grid covering −2.5 to +2.5 standard deviations in x and in y. A grid cell takes the largest value of the points that fall in it.
5. **Blur and reduce.** Each grid is smoothed with a Gaussian blur, then reduced to 12 × 12 by keeping the largest of each 2 × 2 block.
6. **Vector.** The five 12 × 12 images, in the order 0°, 45°, 90°, 135°, endpoint, each read row by row, give 720 values.

The SVM uses an RBF kernel. It learns from the 720 values of the training drawings and predicts the label of a new drawing.

## 3. Fixed Rules

These rules are decided. Do not change them.

- **Language and packages:** Python 3.11 or newer. All code is Python scripts in `src/`; notebooks are not used. Packages: scikit-learn, and NumPy and SciPy, which are installed with it. No other package.
- **Data:** each member keeps the JSON data files in the `data/` folder of their local copy of the repository; Git ignores this folder. Drawings are loaded only through `src/load_data.py`, which applies the data cleaning in `docs/dataset-definition.md`, section 8. JSON data files are never read directly and never committed.
- **Training people:** P1–P5, 1,637 cleaned drawings (P1 328, P2 330, P3 324, P4 329, P5 326).
- **Test people:** P6 (330 drawings) and P7 (328 drawings). Their drawings are never used for training and never used to choose a setting.
- **Input used:** x, y and the stroke of each point. Time and device are not used.
- **Features:** exactly the IDM features of section 2, with the settings in section 4. The only possible changes are the lower limit and the landmark features of section 7.
- **Evaluation:** `src/evaluate.py` (task B2 of `docs/baseline-model.md`), unchanged. The scripts of S2 to S5 may import it and call its function `evaluate()` directly, because its command line accepts only `dummy` and `dollar_p`.
- **Settings:** C, gamma and the blur size are chosen only from P1–P5, with leave-one-person-out: each of the 5 people is tested in turn, with the other 4 as training data.
- **Final test:** run once on P6 and P7, after all choices of section 7 are made and the team lead has read the reasons, and not repeated with other settings.
- **Reported results:** the final test on P6 and P7, and the leave-one-person-out results on P1–P5. The results on P1–P5 are called validation results, because they are used to choose the settings. The results of S5 (number of training people) and S6 (speed) are also reported.
- **Commits:** messages follow `type(scope): summary`, as in `docs/project-direction.md`, section 9.

## 4. Feature Settings

The paper does not give these details. They are fixed for this project before any training, so that every member computes the same features and the comparison with $P stays fair.

| Setting | Value | Reason |
|---|---|---|
| Resampling | Each stroke separately, one point every 1 canvas pixel along the ink. The first and last points of the stroke are kept. | A grid cell takes the largest value of the points inside it, so a cell the ink passes through stays empty if no point falls in it. A cell is 5/24 of a standard deviation wide; with points 1 pixel apart, every cell the ink crosses gets a point whenever the standard deviation is above about 5 pixels. The table of task S1 shows whether any drawing is below this. |
| Standard deviation of 0 | Replaced by 1 pixel. | Only to avoid a division by 0, for example for a perfectly straight line. |
| Points used for the standard deviation | All resampled points of the drawing, not the stored points. | Stored points lie closer together where the pen moves slowly. Resampled points are evenly spaced, so the drawing speed does not change the result. The centre of mass uses the same points. |
| Stroke direction | The angle of the line from the point to the next point of the same stroke; for the last point, from the point before. Angles are computed from the stored x and y and taken modulo 180°. | The four reference angles cover only half a circle, and a line drawn from left to right is the same symbol part as one drawn from right to left. Modulo 180° makes the drawing direction irrelevant. |
| Orientation value | For reference angle r: d = the smallest difference between the angle and r, modulo 180°; value = max(0, 1 − d / 45°). | The rule of the paper: 1 when the angles are equal, falling linearly to 0 at a difference of 45°, the distance between two neighbouring reference angles. |
| Single-point stroke | Orientation values 0, endpoint value 1. | A tap has no direction, but it is the start and the end of a stroke. This keeps the dots of the switches visible in the endpoint image. |
| Grid cell | cell = floor((v + 2.5) / 5 × 24), for v = normalized x or y. Points outside −2.5 to +2.5 are left out. | The grid of the paper: 24 cells covering 2.5 standard deviations on each side. |
| Blur at the edge of the grid | The area outside the grid counts as empty: `gaussian_filter` of SciPy with `mode="constant"` and `cval=0.0`. | The default mode of SciPy mirrors the grid at its edge, which would add ink that was not drawn. |
| No scaling step | The 720 values are used as they are. | Every value is already between 0 and 1, which is one of the scalings that scikit-learn recommends for SVMs. Standardizing each value would also give large weight to pixels that are almost always empty. |
| Score returned by predict | The largest value of the SVM decision function. | `src/evaluate.py` needs a score. This value is not a probability. |

## 5. Tasks

### S1. IDM features

- **File:** `src/idm_features.py`, with one function that takes one drawing and the blur sigma and returns the 720 values.
- **Check:** a script `src/check_idm.py` builds three drawings by hand: a horizontal line, a vertical line, and a single point. It prints, for each, the sum of each of the five 12 × 12 images.
- **Done when:**
  - every vector has 720 values, all between 0 and 1;
  - horizontal line: the 0° image has the largest sum, the 90° image is 0, and the endpoint image is not 0;
  - vertical line: the 90° image has the largest sum and the 0° image is 0;
  - single point: the four orientation images are 0 and the endpoint image is not 0.
- **Also report:** for each label, the smallest standard deviation of x and of y over the training drawings, in canvas pixels, and the number of training drawings with a standard deviation below 5 pixels.
- **Hand in:** both files, the output of the check, and the table of standard deviations.

### S2. SVM recognizer

- **File:** `src/svm_idm.py`, a recognizer with *fit* and *predict* as `src/evaluate.py` expects. *fit* computes the features of the training drawings and trains `sklearn.svm.SVC` with the RBF kernel; *predict* returns the label and the score of section 4. C, gamma and the blur sigma are parameters.
- **Check:** with `src/evaluate.py`, train on P1–P4 and test on P5, with C = 1, gamma = `"scale"` and sigma = 1, twice: once with the real labels, and once with the training labels shuffled at random (fixed random seed).
- **Done when:** both confusion matrices add up to 326; the run with shuffled labels gives below 20% accuracy; the run with real labels gives clearly more than the shuffled run.
- **Hand in:** `src/svm_idm.py` and the output of both runs.

### S2b. Lower limit for the standard deviation

Compare two versions of the features. Everything else is the same in both.

- **No limit:** the features as they are now.
- **5 pixels:** a standard deviation of x or y below 5 pixels is replaced by 5 pixels.

- **Settings:** C = 1, gamma = `"scale"` and sigma = 1 for both versions, as in S2. Only the limit changes, so a difference in the results comes from the limit.
- **Data:** leave-one-person-out over P1–P5. P6 and P7 are not used.
- **Files:** the limit is a new parameter in `src/idm_features.py` and `src/svm_idm.py`, with no limit as the default. The comparison is a new script, `src/compare_std_limit.py`.
- **Done when:** the pooled confusion matrix of each version adds up to 1,637, and with the default the outputs of `src/check_idm.py` and `src/svm_idm.py` are the same as before the change.
- **Hand in:** the filled table, the number of correct drawings per label for both versions, the script, and the choice with its reasons (section 7). The version is chosen before S3 starts.

| Version | P1 | P2 | P3 | P4 | P5 | Mean | Min |
|---|---|---|---|---|---|---|---|
| No limit | | | | | | | |
| 5 pixels | | | | | | | |

### S3. Choosing the settings on the training people

Leave-one-person-out over P1–P5 for every combination below (3 × 3 × 3 = 27 combinations, 5 folds each). Compute the features once per sigma and reuse them.

| Setting | Values | Reason |
|---|---|---|
| C | 0.1, 1, 10 | 1 is the scikit-learn default. scikit-learn advises searching C in steps that are far apart, by multiplying; one factor of 10 on each side tests more regularization (lower C, smoother decision, useful for noisy drawings from new writers) and less (higher C, closer fit to the training drawings). |
| gamma | g / 10, g, 10 × g | g is the scikit-learn default `"scale"`: 1 / (720 × variance of all feature values of the training drawings of the fold). One factor of 10 on each side, for the same reason as C. |
| Blur sigma (grid cells) | 0.5, 1, 2 | The paper gives no value. The blur lets small position differences between writers still overlap. 0.5 is a light blur within one cell; 2 cells equal one pixel of the final 12 × 12 image. More than 2 would start to merge lines that lie close together, such as the plates of a cell or a capacitor. |

| Sigma | C | gamma | P1 | P2 | P3 | P4 | P5 | Mean | Min |
|---|---|---|---|---|---|---|---|---|---|

- **Edge of the grid:** if the best mean is at the smallest or largest value of C, gamma or sigma, report it and decide whether to extend the grid (section 7).
- **Hand in:** the choice of C, gamma and sigma with its reasons (section 7), the filled table, the pooled confusion matrix of the 5 folds for the combination with the highest mean, the time of one full run, the laptop's CPU and RAM, and the script used.

### S4. Final test

Run only after all choices of section 7 are made and the team lead has read the reasons. Train on all 1,637 training drawings and test once on P6 and P7 with `src/evaluate.py`.

- **Hand in:** the full output of `src/evaluate.py`.

### S5. Number of training people

Measures how the accuracy on a new writer changes when the SVM is trained on one, two, three or four people. It uses P1–P5 only and can run before or after S4, once the choices of section 7 are made.

- **Work:** each of the 5 people is the test person in turn. For each test person, train on every possible group of 1, 2, 3 and 4 of the other four people (4 + 6 + 4 + 1 = 15 groups) and test on all drawings of the test person. This gives 75 runs.
- **Settings:** the final settings of section 7 for every run. If gamma is given relative to g, g is computed from the training drawings of each run. The settings are not changed after this experiment.
- **Result per cell:** the mean accuracy over all groups of the same size for that test person.
- **File:** `src/training_people.py`. Compute the features once and reuse them.
- **Done when:** 75 runs are finished, and the row for 4 people equals the S3 row of the chosen settings.
- **Hand in:** the script, the filled table, and the list of all 75 runs (test person, training people, correct / total).

| Training people | P1 | P2 | P3 | P4 | P5 | Mean | Min |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |

**Limits of this experiment:** each person adds about 330 drawings, so more people also means more drawings, and the two effects are not separated. The settings were chosen with four training people, so they may not be the best ones for fewer people.

### S6. Speed

Measures the average time of one recognition, to compare with $P (task E2 of `docs/baseline-model.md`).

- **Work:** train on all 1,637 training drawings with the final settings. Then measure at least 50 recognitions of training drawings. The time of one recognition includes the features and the prediction, but not the loading of the data or the training.
- **Laptop:** the same one as in E2. If that is not possible, E2 with 64 points is measured again on the laptop used here, so that both times come from one laptop.
- **File:** `src/svm_speed.py`.
- **Done when:** the script prints the number of recognitions and the average time.
- **Hand in:** the script, its output, and the laptop's CPU and RAM.

## 6. What to Hand In for Every Task

- The code, committed with a message in the project format.
- The check output or the filled tables.
- A short note (5–10 sentences) in your own words: what the code does, step by step, and one problem you met. Each member must be able to explain their part at the defense.

## 7. Choices Made by the Member

The team lead gives the following choices to the member who carries out S2b, S3 and S4:

- Whether a lower limit of 5 pixels is used for the standard deviation, from the results of S2b. Until this is decided, no limit is used.
- The final C, gamma and blur sigma, from the results of S3.
- Whether the grid of S3 is extended when the best value is at its edge, and with which values.
- Whether landmark features (endpoints, junctions, corners, counts and ratios) are added to the IDM features.

Rules for every choice:

- Use only results on P1–P5, never P6 or P7.
- Write down how the choice will be made before running the experiment, for example how large a difference in accuracy counts as better.
- Give the reasons in a short text in your own words:
  1. What is chosen, and how does it affect the model?
  2. Which results on P1–P5 support it?
  3. Why are the other options not chosen?
- An AI assistant may explain the options and suggest one, but the member makes the choice and writes the reasons.
- Send the reasons to the team lead. The final test S4 starts only after the team lead has read them.

## 8. Risks

- **Flat symbols:** x and y are scaled separately. For a drawing that is almost a horizontal line, such as `switch_closed` with tiny dots, the standard deviation of y is very small, so small up-and-down shakes of the hand become large after scaling.
- **Pixel-level shake:** the direction is measured between points 1 pixel apart, so small shakes of the hand change the orientation values. The blur reduces this, but does not remove it.
- **Look-alike symbols:** the letter inside the ammeter and voltmeter circles, the thin arrow of the variable resistor and the line lengths of cell, battery and capacitor are small details; 12 × 12 images may blur them.
- **New writers:** the SVM learns from 5 people only, so accuracy on P6 and P7 may be clearly lower than in S3.
- **No rejection:** a scribble that is not a symbol still gets a symbol label.
