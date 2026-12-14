# Dataset Definition
 
Items marked "open" are not decided.
 
## 1. Scope
 
- One drawing = one symbol, with short wire stubs on both sides.
- All symbols are drawn horizontally.
- Input: hand-drawn strokes on the screen.
- Output of recognition: one symbol label.
- In the app, strokes are grouped into one symbol by the input mode (see `docs/input-mode.md`). Each training drawing is still one clean symbol.
 
## 2. Symbols (11)
 
Style: rectangle resistor, lamp as a circle with X, switches with small filled dots.
 
| Label | Shape |
|---|---|
| `cell` | 2 vertical lines (one long, one short) |
| `battery` | 4 vertical lines (long, short, long, short) |
| `lamp` | circle with X |
| `switch_open` | two filled dots with a slanted line from the first dot, not touching the second dot |
| `switch_closed` | two filled dots joined by a straight line |
| `resistor` | rectangle |
| `resistor_variable` | rectangle with a diagonal arrow through it |
| `ammeter` | circle with A |
| `voltmeter` | circle with V |
| `capacitor` | 2 equal vertical lines |
| `diode` | triangle with a bar |
 
Later (not in the first round): fuse.
 
Expected look-alike groups (confusion is likely):
- cell, battery, capacitor (parallel vertical lines)
- resistor, resistor_variable
- ammeter, voltmeter (and lamp: all are circles)
 
## 3. Drawing guide
 
- Draw each symbol horizontally, in a natural way.
- Wire stubs: short, about as long as the symbol body (a loose guide, not a strict rule).
- Cell and battery follow the line counts in the table above.
- The dots of the switches are small filled dots.
- Example pictures: one hand-drawn picture per symbol, drawn by the team lead in the style above. The collection page shows them (`docs/collection-page-requirements.md`, section 5).
- Page background: each drawing gets a random page style: blank, lined or dotted. The background is only shown on screen; it is never saved as strokes and never appears in the rendered picture. The demo app may offer the same three styles.
 
## 4. Data sources
 
- Own data (decided): drawn in one collection tool: a web page hosted on GitHub Pages, used on any device. Tablets and phones open the page in their own browser (no bridge app to a laptop). What the page must do is in `docs/collection-page-requirements.md`. Collected in two rounds: 15 drawings per symbol per person in each round, 30 in total. The data is checked after round 1.
- Who draws: the 6 team members (P1–P6), plus one outside person (P7) who is a test person only (see section 6). Totals: 1,980 drawings from the team; 2,310 with P7. About 55 minutes per person at 10 seconds per drawing (an estimate).
- Public data (decided): not used in the first version. The public sets checked (CGHD, Digitize-HCD, one Kaggle set of single symbols) contain images only, no strokes, and paper drawings differ from screen drawings. They may be used later as an extra test set or as related work in the report.
 
### Device plan
 
Five device pairs: tablet + pen, tablet + finger, laptop + finger (touchscreen), phone + finger, laptop + mouse. Each person uses one pair per round, so 2 pairs in total; each pair is used by at least 2 team members, so device and person are not fully mixed up. A and C swap their devices once, between round 1 and round 2.
 
| Person | Round 1 | Round 2 |
|---|---|---|
| A (tablet owner) | tablet + pen | laptop + finger (C's laptop) |
| B (tablet owner) | tablet + finger | tablet + pen |
| C (touchscreen laptop owner) | laptop + finger | tablet + finger (A's tablet) |
| D | phone + finger | laptop + mouse |
| E | laptop + mouse | phone + finger |
| F | phone + finger | laptop + mouse |
| P7 (outside person, test only) | tablet + pen | tablet + finger |
 
Letters A–F are roles; the team lead keeps the list of which member is which letter.
 
## 5. Saved per drawing
 
Exact field names are in `docs/collection-page-requirements.md`, section 9.
 
- label (the symbol name, chosen before drawing)
- strokes (the points of each stroke, in order)
- time of each point
- device of each stroke (mouse, finger or stylus), read automatically from the browser; the device of the drawing is taken from its strokes
- device pair, chosen by the person at the start of a session (one of the five pairs in section 4)
- round (1 or 2)
- canvas size and page style (blank, lined, dotted)
- whether the example picture of the symbol was shown
- number of undos (how many times the Undo button was pressed while drawing)
- picture rendered from the strokes
- person, as a code (P1–P7), never a real name
 
## 6. Test rule
 
The drawings of the test people are used only for testing, never for training.
 
- Test people: P6 and P7.
  - P6 is the team test person and covers phone + finger and laptop + mouse; P7 covers tablet + pen and tablet + finger. With P6 held out, every pair still has at least 2 team members in training.
  - P6 was chosen after round 1, without looking at recognition results or at how easy the drawings look, by a fixed rule: a team member who used phone + finger in round 1 qualified if they finished round 1 completely (165 drawings, correct labels) and could finish round 2. Both qualified, so a coin flip chose P6.
  - If P7 does not finish, only P6 is used for testing.
- Training: the other 5 team members, P1–P5 (1,650 drawings before cleaning; section 8).
- Test: 330 drawings per test person (30 per symbol); 660 with P7, before cleaning. Results are reported per test person and together.
 
## 7. Input-mode test set
 
Tests how the app groups strokes on a canvas with other ink (see `docs/input-mode.md`). It is separate from the main dataset above.
 
Rules:
- The main collection stays natural: nobody pauses on purpose in the main drawings, because their natural pauses are used to set the time limit.
- No tuning on this set: the hold and grouping limits are set from the main data of the training people only (not the test people), then this set is run once.
- The true group is saved: for each canvas, which strokes really belong to each symbol (or none).
 
Collection tool:
- The same web page as the main collection, with a second mode: scene mode.
- Scene mode gives guided steps (for example "Write R1", then "Draw resistor, then hold"). The wording of every step, the order of the canvases and the lists of texts, doodles and symbol pairs are in `docs/collection-page-requirements.md`, section 8. Each stroke is saved with the step it was drawn in, so the true group is saved automatically. The person can undo a stroke or redo a step.
- A simple lasso tool records the loop for case 8. It does not recognize anything.
- Page style: random (blank, lined or dotted), as in the main collection.
- The page saves raw strokes only and applies no grouping rules, so any hold or grouping rule can be replayed on the data later.
- The long pause of case 1 is 20 s, because the longest natural pause inside one drawing in the main collection (rounds 1 and 2) is 12.9 s. Natural pauses are measured between two strokes of one drawing, in drawings without Undo; one much longer pause (35.6 s) is counted as an interruption, not a natural pause.
  - Risk: case 1 tests the grouping only if the time limit of draw then hold is set below 20 s. If the limit is set above 20 s, a 20 s pause never splits a symbol and case 1 passes without testing anything; this is then written as a limitation in the report.
- Risk: in case 7, a long gap between S1 and S2 (for example while reading the next step) can split the two symbols by time alone, so the canvas does not test whether they are joined. In the evaluation, case 7 canvases where the gap between the last stroke of S1 and the first stroke of S2 is longer than the time limit are counted separately and reported.
 
Who draws:
- the team test person (P6), and
- 2 people outside the team (O1 and O2), who are not in the main dataset.
- P7 does not draw this set.
 
Devices: three device pairs are used: phone + finger, laptop + mouse and tablet + pen. Each person draws all of their canvases on one device pair, and each pair is used by one person.
 
Amount: 11 canvases per case per person, one for each symbol. 8 cases × 11 = 88 canvases per person; 264 in total.
- Cases 4 and 5 (no symbol): 11 different pieces of text or scribbles.
- Case 7 (two symbols): 11 different pairs.
 
When: after the main collection (rounds 1 and 2), because the long pause in case 1 must be longer than the longest natural pause found in it.
 
| # | Case | Expected result |
|---|---|---|
| 1 | Long pause in the middle of a symbol (for example, after the circle, before the A) | One symbol, not split |
| 2 | Handwriting right next to the symbol (for example "R1") | Symbol recognized, text stays ink |
| 3 | Symbol drawn connected to the end of an existing wire (touching it, not drawn over it) | Symbol recognized, wire stays ink |
| 4 | Accidental hold at the end of handwriting | Stays ink |
| 5 | A scribble that is not a symbol, then hold | Stays ink |
| 6 | Shaky hold (especially with a finger) | Recognized correctly; the squiggle is removed |
| 7 | Two symbols drawn without a hold between them | Not replaced with one wrong symbol |
| 8 | Lasso cuts through part of a nearby stroke: the symbol, with its own short wires, overlaps the middle of a horizontal wire that runs across the canvas (a small slant or offset is fine; exact alignment is not needed) | Only the symbol's strokes are used |
 
Saved per canvas (exact field names in `docs/collection-page-requirements.md`, section 9):
- all strokes (points in order, time of each point)
- device of each stroke (mouse, finger or stylus), read automatically from the browser
- device pair, chosen by the person at the start of a session
- the step each stroke was drawn in, and its true group (which symbol it belongs to, or none)
- label of each symbol on the canvas
- the text or doodle the person was asked to draw (cases 2, 4 and 5)
- lasso loop (case 8 only)
- case number
- canvas size and page style (blank, lined, dotted)
- whether the example picture was shown, and the number of undos
- person, as a code (P1–P6 for team members, O1–O2 for outside people), never a real name
 
## 8. Data cleaning
 
The raw JSON files are never edited. The cleaning is applied when the data is loaded, by `src/load_data.py` in the recognition repository. The rules were fixed before any recognition results, are the same for training and test people, and are used for both rounds. Only drawings that are not a real try at the label are removed; messy but real drawings are kept, so test accuracy is not made to look better.
 
Rules:
1. **Repeated points.** A point that is an exact copy of the point just before it (same x, y and time) is removed. A point at the same place with a later time is kept, because it shows a pause. In rounds 1 and 2, 26,226 of 333,750 points (7.9%) are removed.
2. **Tiny marks.** A drawing whose ink fits in a box smaller than **10 px** on its longest side (canvas pixels) is removed, because it is a tap or a tiny mark, not a real try at the label. The size was chosen by listing the drawings below 5, 10, 20, 30 and 40 px. The smallest drawing that is kept is 44 px, and a tap is only a few pixels, so 10 px leaves a wide margin. The rule checks whole drawings, never single strokes, so the small dots of the switches are not affected. In rounds 1 and 2, no drawing is removed by this rule.
3. **Wrong labels.** A drawing that shows another symbol than its label is removed, not relabelled. In every case found, the person drew the symbol of the previous drawing.
4. **Not only the symbol, or not the symbol.** A drawing with ink that is clearly not part of the symbol (a stray stroke, extra ink drawn over it), or that is not the symbol (a missing part, unfinished), is removed as a whole drawing. Its strokes are never edited.
 
Rules 3 and 4 are applied by drawing id, after a visual check of every drawing:
 
| Id | Label | Reason |
|---|---|---|
| P1_r1_0140 | `ammeter` | Wrong label |
| P1_r1_0141 | `resistor` | Wrong label |
| P3_r1_0099 | `diode` | Wrong label |
| P3_r1_0109 | `lamp` | Wrong label |
| P5_r1_0107 | `capacitor` | Wrong label |
| P5_r1_0109 | `switch_open` | Wrong label |
| P5_r1_0010 | `lamp` | Stray stroke |
| P3_r2_0070 | `cell` | Wrong label (drawn as a diode) |
| P3_r2_0135 | `lamp` | Wrong label (drawn as a voltmeter) |
| P4_r2_0004 | `switch_open` | Stray stroke |
| P7_r2_0113 | `ammeter` | Stray stroke |
| P7_r2_0161 | `voltmeter` | Stray stroke |
| P5_r2_0151 | `cell` | Extra ink drawn over the symbol |
| P3_r2_0097 | `switch_closed` | Not the symbol: the line between the dots is missing |
| P3_r2_0078 | `switch_open` | Not the symbol: unfinished (one slanted line and part of a dot, no wires, 37 px) |
 
Kept on purpose:
- P2_r1_0065 and P3_r2_0110: they contain pauses of 58 s and 35.6 s. These pauses are counted as interruptions and are left out only when the time limit of draw then hold is set.
- P3_r1_0053 (`switch_closed`, laptop + finger): its two dots were drawn with a stylus. They belong to the symbol, so the drawing is kept; it is left out only when accuracy is counted per device.
 
Result: 15 of 2,310 drawings are removed (0.6%): 13 from the training people, 2 from P7 and none from P6.
 
| | Before cleaning | After cleaning |
|---|---|---|
| Training (P1–P5) | 1,650 | 1,637 |
| Test, P6 | 330 | 330 |
| Test, P7 | 330 | 328 |
 
## 9. Open
 
- Accuracy per drawing method (mouse, finger, stylus), and an extra experiment (train without stylus, test on stylus): decided when the data exists.
- Other orientations of symbols: later, not decided.