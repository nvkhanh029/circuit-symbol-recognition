# Input Mode
 
How the app decides which strokes form one symbol.
 
## Decided
 
- The canvas contains other ink (handwriting, wires), not only symbols. So the app, not the recognizer, decides which strokes form one symbol.
- Draw then hold is the main input mode. Lasso is a second mode the user can choose, and the backup.
- In both cases below, the recognizer receives one group of strokes and returns one label. The choice of input mode does not change the recognition method.
 
## Case 1: Draw then hold (main mode)
 
- End of a symbol: the user holds the pen still at the end of the last stroke.
- Start of a symbol: a stroke joins the group only if it is recent (time gap) and close (distance) to the other strokes. The time-gap and distance limits are measured from the data, not guessed.
- Risks:
  - Slow drawers pause in the middle of a symbol and split it.
  - Text written right next to the symbol is grouped with it.
  - Hold jitter adds a small squiggle at the end.
  - Accidental hold: the user pauses at the end of normal handwriting, and the app replaces it with a symbol.
 
### Mitigations (ideas, not tested)
 
- Keep as ink when unsure: if the best recognition score is poor, leave the strokes unchanged. The score limit is measured from data ($P has no "unknown" result).
- Hold detection: a hold is the pen staying inside a small circle for a short time. Both values are tuned by testing; finger may need a bigger circle than mouse or stylus.
- Jitter: before recognition, remove all points recorded after the pen entered the hold circle (uses the time of each point).
- Grouping: distance is the main rule; time is only a loose limit. A close stroke joins the group even after a pause, unless the pause is very long.
- Time limit: set above the longest pause inside one drawing in the collected data. The data shows pauses inside a symbol only, not between symbols.
- Boundary: a hold or a recognition always closes the group. Strokes drawn before it never join the next symbol.
- Text next to the symbol: measure distance to the group's bounding box with a small margin.
- Retry without extra strokes (only if testing shows the problem is common): if the score is poor, recognize again without the oldest or farthest stroke and keep the better result.
- On/off setting for draw then hold, so users who only write text are not affected.
- Evaluation: run the input-mode test set (`docs/dataset-definition.md`, section 7) and count grouping errors separately from label errors.
 
### What current apps and research show
 
- Apple Notes (iOS 14+), GoodNotes, Notability and OneNote all use draw then hold for shapes. None of the pages read gives the hold time; they say "a moment" or "a brief moment".
- These apps snap simple geometric shapes (circle, rectangle, triangle, arrow). The pages do not say how they group several strokes. GoodNotes has an optional "Snap to Endpoints" that joins separate strokes whose ends meet (for example a triangle in three strokes).
- All of them let the user turn the feature off or use a separate shape tool. Apple uses undo to go back to the hand-drawn ink.
- No page read describes jitter removal, time-gap rules or an "unknown" result.
- Peterson et al. (AAAI 2010) grouped strokes in hand-drawn digital circuit sketches (192 sketches, 24 students). Their grouper uses 1 time feature and 12 distance features. A simple rule with a distance limit and a time-gap limit grouped about 69% of shapes perfectly; their learned grouper reached 79.5%. This is full-diagram grouping, a harder task than ours.
 
## Case 2: Lasso selection (second mode and backup)
 
- The user circles the strokes of one symbol. The app recognizes the strokes inside the lasso.
- No new data and no new model: it uses the same recognizer as Case 1.
- Parts to build:
  1. Tool switch between pen and lasso, so the app knows whether a loop is ink or a selection.
  2. Find the strokes inside the loop with a point-in-polygon check.
  3. Rule for strokes only partly inside: for example, a stroke counts if most of its points are inside the loop. The team chooses and tests this rule.
  4. Same final steps as Case 1: send the strokes to the recognizer, keep them as ink if the score is poor, and replace them with the clean symbol.
- Risk: the lasso catches part of a nearby wire or text. That ink is not in the training data.
- Evaluation: case 8 of the input-mode test set (`docs/dataset-definition.md`, section 7).
 
Sources:
- Gadget Hacks, iOS 14 shape recognition: https://ios.gadgethacks.com/how-to/make-perfect-shapes-notes-drawings-annotations-with-ios-14s-new-shape-recognition-tool-0337673
- GoodNotes blog, shape recognition: https://www.goodnotes.com/blog/shape-recognition
- Notability support, Perfect Shapes: https://support.gingerlabs.com/hc/en-us/articles/226905028-Creating-and-Styling-Perfect-Shapes
- WPS, OneNote hold to Ink to Shape: https://www.wps.com/office-quick-solution/office-app-problems/how-to-fix-hold-to-ink-to-shape-not-working-in-onenote/
- Peterson, Stahovich, Doi and Alvarado, "Grouping Strokes into Shapes in Hand-Drawn Diagrams", AAAI 2010: https://www.cs.ucf.edu/courses/cap6105/readings/peterson2010.pdf
 