# Collection Page Requirements

Requirements for the web page that collects the drawing data. What to collect is defined in `docs/dataset-definition.md`; this file says what the page must do. Everything here is decided.

## 1. Platform and hosting

- HTML + JavaScript, hosted on GitHub Pages.
- A separate public repository that holds only the page.
- Works in the device's own browser on all 5 device pairs: tablet + pen, tablet + finger, laptop + finger (touchscreen), phone + finger, laptop + mouse. No bridge app.
- The repository never contains collected data, real names, or the list of which person has which code.

## 2. Modes and language

- **Main mode**: collects the main dataset. Built and published first.
- **Scene mode**: collects the input-mode test set. Built after main mode; used after round 1. The main collection never waits for scene mode.
- **Language**: all text on the page is available in Vietnamese and English, with a button to switch, because people outside the team may not read English well. Vietnamese is the default; the choice is remembered on the device. A team member checks the Vietnamese texts, especially the scene-mode steps and the scene guide, before the input-mode test set is collected.
- Saved data always uses the English names (labels, device pairs, page styles, devices, doodles), whatever the page language.

## 3. Session start (both modes)

- The person first chooses the mode: main or scene. The list of person codes and the round field follow the mode.
- The person chooses their person code from a list: P1–P7 in main mode; P1–P6, O1–O2 or TEST in scene mode. The page shows codes only, never names. The team lead sends each person their code privately (for example "You are P3"). The page is public, so a list of names in it would make the name-to-code link public.
- **TEST** (scene mode only) is a short practice run. It is used to try the page and to check that a person understands the steps before their real scene session.
  - 8 canvases: one canvas per case, in case order, each with a random symbol, text, doodle or symbol pair, chosen as in section 8. The top bar shows "TEST" before the case, and the code list shows "TEST (practice, not saved)".
  - A TEST run is never saved on the device and sends no progress message. It never continues: every Start begins a new run, and the device pair can always be changed.
  - Download works as in a real session (file `TEST_scene_<date>.json`). The person downloads the file before closing the page and sends it to the team lead, who renames it with the person's code. TEST files are practice only: they are kept apart from the collected data files and are never used as data.
- The person chooses their device pair from a list (one of the 5 pairs). The device pair can be changed only before the first drawing is saved: the person reloads the page and chooses again (there is no extra button). After the first saved drawing it is locked. The page checks it against the real device of the strokes (section 7).
- In main mode, the person chooses the round (1 or 2). The round is saved with each drawing. Scene mode has no round, and the round field is hidden.
- Round 2 opens only when the team lead allows it. The team lead types "open" in cell B1 of the tab `settings` of the private Google Sheet (A1 says `round2`). Capital letters and spaces do not matter; anything else in B1, or no tab `settings`, means closed. The page asks the Apps Script web app when it is opened and again when the internet comes back (section 10). Until round 2 is open, it cannot be chosen.
  - The last answer is remembered on the device and used when the web app cannot be reached. With the internet, the fresh answer always wins.
  - Closing round 2 again (changing B1) only stops new round 2 sessions: a person who has a round 2 session saved on the device can still continue it.
  - A person waiting on the start screen sees a change only after reloading the page.
  - If the Apps Script does not work in the tests, a setting file in the page's repository is used instead.
- The last choice of mode, person code, device pair and round is saved on the device and pre-fills the start screen when the page is opened again (section 6). When a session of the chosen person and round (in scene mode: of the chosen person) is saved on the device, its device pair is used and cannot be changed.

## 4. Short guide

Before the first drawing of a new main round 1 session, and before the first canvas of a new scene session (including every TEST run), the page shows a short guide on one screen. It is not shown when a saved session continues. It can be opened again at any time with a "Guide" button; the guide shown is the one of the mode in use.

Main mode content:
1. What this is: you draw 11 circuit symbols for our project. One round takes about 30 minutes (estimate: 165 drawings × about 10 seconds).
2. Choose your code (the team lead sent it to you) and your device pair.
3. Draw the symbol shown, horizontally, with a short wire on both sides. Draw at your normal speed. Do not pause on purpose.
4. The example picture shows the symbol. If you know it, you can hide the example.
5. "Undo" removes your last line. "Next" saves the drawing.
6. You can stop at any time. To continue, open the page again on the same device and the same browser (not private or incognito mode).
7. At the end of each sitting, press "Download" and upload the file to the team's Google Drive folder. On iPhone or iPad, do not leave the page unused for more than 7 days.

Scene mode content:
1. What this is: you draw 88 short scenes for our project: circuit symbols together with text, wires and other ink. It takes about 20–30 minutes (estimate).
2. Choose your code (the team lead sent it to you) and the device you are using.
3. Follow the steps at the top, one by one. Press "Next step" after each step, and "Next" after the last step. Draw the symbols horizontally, as in the example picture.
4. "Hold" means: at the end of the line, keep your pen or finger still for about 1 second, then lift it.
5. "Undo" removes your last line. "Redo step" removes all lines of the current step.
6. Same as main mode, item 6.
7. Same as main mode, item 7.

## 5. Main mode

- The page shows the symbol label before each drawing. The person draws that symbol.
- 11 symbols × 15 drawings = 165 drawings per person per round.
- The order of symbols is mixed (not 15 of the same symbol in a row), so drawings are less repetitive.
- The drawing guide is shown: draw horizontally, in a natural way; short wire stubs on both sides, about as long as the symbol body; cell and battery follow the line counts.
- A small example picture of the symbol is shown, because not everyone knows the symbols. A show/hide button lets people who know the symbol hide it and draw naturally. The example is shown by default; the show/hide choice is remembered on the device.
- The example picture is shown in a corner of the canvas. It does not block drawing: a stroke can start on top of it or pass over it, because touches go through the picture to the canvas. Only the small show/hide button does not draw. The example picture is never part of the strokes or the rendered picture.
- Whether the example was shown is saved with each drawing (`example_shown`), so the team can check later whether people copied it. It is `true` only if the example picture was on the screen at any moment between the first stroke of the drawing and Next; otherwise it is `false`, also when the picture was hidden before the first stroke or could not be loaded.
- The example pictures are the team lead's hand-drawn set, one picture per symbol, in the style of `docs/dataset-definition.md`, section 2 (for example the lamp as a circle with X, the resistor as a rectangle, the switches with filled dots). In the page they are black on a transparent background, with the grid of the original paper removed.
- Each drawing gets a random page style: blank, lined or dotted. The style is shown on screen only; it is never saved as strokes and never appears in the rendered picture. The style name is saved.
- The rendered picture (`image`) is a PNG made from the final strokes, after any Undo: black pen, 3 px wide, on a white background, at the canvas size in screen pixels (scale 1). The page style is not in it. The strokes are the master data; the picture can be made again from them.
- The page never asks the person to pause or hold. Natural pauses are needed to set the time limit of draw then hold.
- An "Undo" button that removes the last stroke (it can be pressed again and again), and a "Next" button to save the drawing. Undone strokes are not saved. The times of the remaining strokes stay as recorded; if all strokes are undone, time starts again at the next first touch.
- The number of times Undo was pressed is saved with each drawing (`undo_count`). The gap between two strokes may include the time spent on an undone stroke, so the team can leave out drawings with `undo_count` above 0 when measuring natural pauses.
- A progress counter (for example "57 / 165").

## 6. Resume

- After every saved drawing (main mode) or canvas (scene mode), the page saves the session data on the device: person code, device pair, round, mode, all saved drawings or canvases, progress, and the order of the remaining symbols or canvases. Each drawing or canvas is written on its own, together with a small session record, in one step that succeeds completely or not at all. A TEST run is the exception: it is never saved (section 3).
- In main mode, one session is saved per person code and round; in scene mode, one session per person code. So two people can use the same browser without mixing their drawings.
- Storage method: **IndexedDB**. Reason: browser local storage is limited to about 5 MiB per origin (MDN), while IndexedDB can store much more. One round with a picture inside each drawing may be larger than 5 MiB (estimate, not measured: about 165 drawings × tens of KB each). The size of one real session is checked during the tests in section 11.
- The page asks the browser for persistent storage (`navigator.storage.persist()`). Safari and Chrome decide automatically, so this lowers the risk of data loss but does not remove it.
- When the page is opened again, the start screen is pre-filled with the last choice (mode, person code, device pair, round). If a session is saved for the chosen person and round (scene mode: the chosen person), the screen shows how many drawings or canvases are saved (for example "57 / 165"), the device pair is shown locked, and the Start button says Continue. The session then continues from the last saved drawing or canvas; a drawing or canvas that was not saved yet is drawn again from its first step. A session that is already finished opens with a "Done" message, and only Download works.
- If saving on the device does not work (the browser has no IndexedDB, private mode, storage full), the page shows a warning on the start screen or on top of the drawing area. Drawing continues, saving stops after the first failed save, and the page warns before the person leaves the page. The page also warns before leaving while a save is still running. Download is then the only way to keep the drawings.
- Limits (told to every person in the guide, section 4):
  - Resume works only on the same device and the same browser, and not in private or incognito mode.
  - In Safari (iPhone, iPad, Mac), saved data can be removed if the page is not used for 7 days.
- Because of these limits, the page reminds the person to download their JSON file (section 9) often, for example at the end of each sitting.

## 7. Drawing area and recording strokes (both modes)

- No zoom anywhere on the page.
  - The canvas does not scroll or zoom while drawing (CSS `touch-action: none` on the canvas).
  - The rest of the page has no double-tap zoom (CSS `touch-action: manipulation` on the page). On iPad, a double tap on the step panel or the top bar must not zoom the page.
  - Pinch zoom is also blocked in the code (the gesture events and any move with two or more fingers are cancelled), so the page does not rely on the viewport tag alone.
  - Each main drawing holds one symbol, so the drawing area fills the available screen and people can draw at a comfortable size.
- The spacing of the lined and dotted page styles is set in screen size and adjusted during the device tests (section 11), especially on phones.
- Each stroke is saved as its points in order, with the time of each point, in milliseconds from the start of the drawing.
- The device of each stroke is read automatically from the browser. Browser Pointer Events give `pointerType` = `"mouse"`, `"pen"` or `"touch"`, or an empty string if the device is unknown (confirmed, MDN). The page saves these as `mouse`, `stylus`, `finger` or `unknown`.
- **Device check**: the page compares the device of each stroke with the chosen device pair.
  - `mouse` fits `laptop_mouse`.
  - `stylus` fits `tablet_pen`.
  - `finger` fits `tablet_finger`, `laptop_finger` and `phone_finger`.
  - `unknown` never triggers a message.
  - A finger cannot tell a tablet from a laptop or a phone, so only some mistakes are caught.
  - The check runs when a stroke ends, never during the stroke, so the line stays visible. On a mismatch the page shows a large message in the middle of the screen, in the page language, naming the chosen device pair:
    - **Stop** (only before the first drawing is saved, and only if the setting `DEVICE_CHECK_BLOCKS` is on): the mismatching stroke is not saved, drawing is stopped, and the message has only a Reload button. The person reloads the page and chooses again.
    - **Warning** (in every other case): the message says to reload the page and choose again if no drawing is saved yet, or to tell the team lead if one is saved. It has a Close button. The stroke is kept and saved as it is. The warning is shown at most once per session, so a palm touch does not trigger it again and again. Later mismatches are found by comparing `device` and `device_pair` in the data.
  - `DEVICE_CHECK_BLOCKS` is a setting in the page code. It stays off (warning only) until all 5 device pairs are tested on real devices, so a device that reports its input wrongly cannot block a person.
  - The message is not saved in the data.
  - The button of a message works only 500 ms after the message appears (setting `MODAL_BUTTON_DELAY_MS`). A message often appears when a finger lifts, and the tap that follows must not close it by accident.
- **Palm rejection** (tablet + pen only): a palm resting on the screen must not draw lines or trigger the device message.
  - Pen first: if a pen touches down while a touch stroke is still active (a palm already on the screen), the touch stroke is dropped (not saved) and the pen stroke is kept.
  - After the first pen stroke in the session, touches are ignored: they are not drawn, not saved, and never trigger the device message. A touch that arrives while a pen stroke is active is not counted.
  - Before any pen stroke, touches are recorded as usual and the device check applies, so a person who chose "tablet + pen" but draws with a finger is still caught.
  - Finger warning: if a number of ignored touches (setting `IGNORED_TOUCH_LIMIT`, 2 for now, to be tuned on the real tablet) come in a row with no pen stroke between them, the page shows a message when the last touch ends, so a person who thinks drawing with a finger is fine is told that finger strokes are ignored and that they should use the pen. Before the first drawing is saved, the message also says to reload and choose again; after it, it says to tell the team lead. It has a Close button. A pen stroke, or the message itself, starts the count again.
  - The same rules apply to the lasso loop in scene mode.
- The canvas size, page style, person code and device pair are saved.

## 8. Scene mode

From `docs/dataset-definition.md`, section 7:
- 8 cases × 11 canvases = 88 canvases per person (a TEST run has 8 canvases, section 3).
- Each stroke is saved with the step it was drawn in and its true group, so the true group of each stroke is saved automatically.
- Random page style (blank, lined or dotted), as in main mode.
- The page saves raw strokes only and applies no grouping rules.

### Order and content of the canvases

- The canvases come case by case: the 11 canvases of case 1, then case 2, and so on, so the steps stay the same for 11 canvases in a row. Inside each case, the symbols, texts and doodles are in random order.
- Cases 1, 2, 3, 6 and 8: each of the 11 symbols once per case.
- Case 2: the text written next to the symbol is one of R1, R2, C1, D1, K1, L1, E1, A1, V1, 5V, 2A (each once).
- Case 4: the text is one of Ohm, 12 V, I = 2A, U = IR, test, note, Bài 3, mạch, điện trở, dòng điện, ok (each once).
- Case 5: the doodle is one of star, heart, cloud, smiley face, spiral, house, flower, sun, tree, fish, zigzag (each once). Some are round or boxy on purpose (smiley face, sun, house), because they look a little like symbols and test "keep as ink".
- Case 7: the 11 symbols are shuffled and each one is paired with the next one (the last with the first), so every symbol is S1 once and S2 once. The pairs are new for each person and come in random order.
- The text or doodle of a canvas is saved as `prompt` (section 9). Doodles are saved by their English name.

### Screen

- A step panel under the top bar lists all steps of the canvas; the current step is marked with a background color, not bold text, so the panel never changes height while the person draws. The hold instructions inside the step texts are always bold; they never change while the person draws.
- Under the steps, a short hint says what "hold" means (with "Hold" in bold).
- On canvases with a symbol, a wire hint follows:
  - Case 3: "Do not draw over the wire." (the wire of step 1 is already the wire on one side of the symbol).
  - Cases 1, 2, 6, 7 and 8: "Draw every symbol with a short wire on both sides, as in the example picture."
  - Cases 4 and 5 have no wire hint.
- The top bar shows the case (for example "Case 3 / 8") and the progress (for example "23 / 88").
- The example picture and its show/hide button work as in main mode (section 5). The picture shows the symbol of the current step: in case 7, S1 in step 1 and S2 in step 2; in steps that draw text or a wire, the symbol of the canvas. Cases 4 and 5 have no example. `example_shown` is saved per canvas, with the same meaning as in main mode.
- The buttons: Undo, Redo step, Lasso (case 8 only), Download, Next. On a narrow screen they go on two lines instead of cutting their text. The buttons and the step panel are set before the canvas size is fixed, so the canvas never changes size while the person draws.

### Steps and buttons

- "Next step" moves to the next step; it works only when the current step has ink. On the last step the button says "Next" and saves the canvas.
- "Undo" removes the last stroke. If that stroke belongs to an earlier step, the page goes back to that step. In the lasso step, Undo first removes the loop.
- "Redo step" removes all strokes of the current step (in the lasso step: the loop). Earlier steps stay.
- Each press of Undo or Redo step is counted in `undo_count`. Removed strokes are not saved. The times of the remaining strokes stay as recorded; if nothing is left, time starts again at the next first touch.
- Case 1, step 2: a countdown of 20 s (setting `SCENE_LONG_PAUSE_MS`) is shown on the canvas. Drawing, Undo, Redo step and Next are blocked while it runs; at the end, step 3 starts by itself. The 20 s is longer than the longest natural pause inside one drawing in the main collection (12.9 s in rounds 1 and 2; see `docs/dataset-definition.md`, section 7). If Undo goes back to step 1, the countdown runs again after step 1.
- Case 8, step 3: the person presses "Lasso", then draws a loop. The loop is shown as a dashed line and saved in `lasso`, never as a stroke. A new loop replaces the old one; a single tap is not a loop. Before Lasso is chosen, the canvas does not draw in this step. The Lasso button is shown for the whole canvas of case 8 and works only in step 3. The lasso recognizes nothing.

### Step wording

`[S]` is the symbol chosen by the page; `[text]` and `[doodle]` come from the lists above (on the page, each doodle name includes "a", for example "a star"). Text in bold below is bold on the page. "Hold" means: keep the pen still for about 1 second at the end of the stroke. The 1 second is an instruction for the person only; the page does not detect holds. The Vietnamese texts give the same instructions.

| Case | Steps shown |
|---|---|
| 1 Long pause | 1. Draw part of a [S], then lift your pen. 2. Wait until the timer ends. 3. Finish the [S], then **hold at the end**. |
| 2 Text next to the symbol | 1. Write: [text]. 2. Draw a [S] right next to the text, then **hold at the end**. |
| 3 Connected to a wire | 1. Draw a long straight wire (a horizontal line). 2. Draw a [S] starting at the end of the wire, touching it, then **hold at the end**. |
| 4 Hold after text | 1. Write: [text]. At the end of the last letter, **keep your pen still for about 1 second**. |
| 5 Scribble | 1. Draw [doodle] (not a circuit symbol), then **hold at the end**. |
| 6 Shaky hold | 1. Draw a [S]. At the end, **hold**, but let your hand move a little. |
| 7 Two symbols | 1. Draw a [S1]. **Do not hold.** 2. Right after, draw a [S2] next to it, then **hold at the end**. |
| 8 Lasso | 1. Draw a long wire across the whole canvas (a horizontal line). 2. Draw the whole [S] on top of the middle of the wire (no need to line it up exactly), with its own short wires. **Do not hold.** 3. Choose the lasso and draw a loop around the [S]. It is OK if the loop crosses the wire. |

In English, "a" becomes "an" before a vowel (for example "an ammeter").

True group of the strokes of each step:

| Case | Step 1 | Step 2 | Step 3 |
|---|---|---|---|
| 1 | symbol (group 1) | timer, no strokes | symbol (group 1) |
| 2 | text (`null`) | symbol (group 1) | – |
| 3 | wire (`null`) | symbol (group 1) | – |
| 4 | text (`null`) | – | – |
| 5 | doodle (`null`) | – | – |
| 6 | symbol (group 1) | – | – |
| 7 | S1 (group 1) | S2 (group 2) | – |
| 8 | wire (`null`) | symbol (group 1) | loop (`lasso`) |

## 9. Data export

- The drawings leave the page only as a **JSON** file that the person downloads.
- Every person, including the outside people (P7, O1–O2), uploads the file to the team's private **Google Drive folder**.
- The folder is shared only with named people (the team members and the outside people), never with "anyone with the link". Everyone with access can see all files; this is accepted because the files contain codes only, never names.
- The rendered picture of each main drawing is saved inside the JSON file.
- File name: person code, mode, round and date, for example `P3_main_r1_2026-11-25.json`. Scene mode has no round: `O1_scene_2026-12-05.json`. A TEST run gives `TEST_scene_<date>.json` (section 3).
- The person can download at any time, and also at the end of the session.

### JSON fields

Main mode file:

```json
{
  "format_version": 1,
  "mode": "main",
  "exported_at": "2026-11-25T14:20:00+07:00",
  "drawings": [
    {
      "id": "P3_r1_0001",
      "person": "P3",
      "round": 1,
      "device_pair": "tablet_pen",
      "label": "resistor",
      "started_at": "2026-11-25T14:02:11+07:00",
      "canvas": { "width": 800, "height": 500 },
      "page_style": "lined",
      "example_shown": true,
      "undo_count": 0,
      "strokes": [
        { "device": "stylus", "points": [[120.5, 240.0, 0], [121.0, 241.5, 16]] }
      ],
      "image": "data:image/png;base64,..."
    }
  ]
}
```

- `points`: [x, y, time in ms]. x and y are measured from the top-left of the canvas.
- Every drawing repeats `person`, `round` and `device_pair`, so files can be merged safely later.
- `device_pair` values: `tablet_pen`, `tablet_finger`, `laptop_finger`, `phone_finger`, `laptop_mouse`.
- `label` values: the 11 labels in `docs/dataset-definition.md`, section 2.
- `page_style` values: `blank`, `lined`, `dotted`.
- `example_shown`: `true` if the example picture was on the screen at any moment between the first stroke of this drawing and Next, otherwise `false`.
- `device` values: `mouse`, `stylus`, `finger`, `unknown`.
- `undo_count`: how many times Undo was pressed while drawing this drawing (0 if never).
- `image`: the rendered picture as a PNG data URL (section 5).

Scene mode file:

```json
{
  "format_version": 1,
  "mode": "scene",
  "exported_at": "2026-12-05T10:20:00+07:00",
  "canvases": [
    {
      "id": "O1_scene_012",
      "person": "O1",
      "device_pair": "tablet_pen",
      "case": 2,
      "started_at": "2026-12-05T10:05:40+07:00",
      "canvas": { "width": 800, "height": 420 },
      "page_style": "dotted",
      "example_shown": true,
      "undo_count": 0,
      "prompt": "R1",
      "symbols": [ { "group": 1, "label": "resistor" } ],
      "strokes": [
        { "device": "stylus", "step": 1, "group": null, "points": [[100.0, 120.0, 0], [101.5, 125.0, 16]] },
        { "device": "stylus", "step": 2, "group": 1, "points": [[160.0, 118.0, 2310], [161.0, 119.5, 2326]] }
      ],
      "lasso": null
    }
  ]
}
```

- `id`: person code, `scene` and the canvas number from 001 to 088 (001 to 008 in a TEST run).
- `case`: 1–8.
- `prompt`: the text of cases 2 and 4, or the English name of the doodle of case 5 (`star`, `heart`, `cloud`, `smiley_face`, `spiral`, `house`, `flower`, `sun`, `tree`, `fish`, `zigzag`); `null` in the other cases.
- `symbols`: the `group` number and `label` of each symbol on the canvas; an empty list in cases 4 and 5.
- `strokes`: each with `device`, `step` (1–3), `group` (the symbol's group number, or `null` for ink that is not a symbol) and `points`.
- `lasso`: the points of the loop ([x, y, time in ms]), case 8 only; otherwise `null`.
- `example_shown` and `undo_count`: as in main mode, for the whole canvas; `undo_count` counts Undo and Redo step.
- No round and no image, because `docs/dataset-definition.md`, section 7, does not ask for them.

## 10. Progress tracking

- So the team lead can see who has started and how far each person is, the page sends a small progress message to a private Google Sheet, through a Google Apps Script web app.
- The page sends a message after every saved drawing (main mode) or canvas (scene mode). A TEST run sends no message.
- The message contains progress only: person code, mode, round, number of saved drawings (for example 57 / 165) and time. It never contains drawings or names.
- The same web app tells the page whether round 2 is open (section 3).
- The Sheet is private to the team lead.
- If sending fails (for example no internet), drawing continues normally; the page tries again later. Progress tracking never blocks collection.

How it works:
- The web app address is the setting `PROGRESS_URL` in `app.js`. It is public on purpose, because the browser must know it; it is not a secret. When it is empty, nothing is sent and round 2 stays closed.
- Each message is `{ person, mode, round, count, total, time }`, where `total` is 165 in main mode and 88 in scene mode, `round` is `null` in scene mode, and `time` is the page's local time (for example `2026-11-25T14:02:11+07:00`). The page sends a list of messages in one request: `{ "messages": [ ... ] }`.
- A message that could not be sent waits on the device (browser local storage, at most 400 messages; the oldest are dropped first). The waiting list is sent again after the next saved drawing, when the internet comes back, and when the page is opened again. A message is removed from the list only when the script answers `ok: true`. Sending never shows a message to the person.
- The script (`Code.gs`) lives in the Sheet (Extensions > Apps Script). A copy is kept in the page repository, folder `apps-script/`, for reading and history; GitHub does not run it.
- The script writes one row per valid message in the tab `progress`, which it creates with a header row the first time. Columns: `received_at` (Google's time), `person`, `mode`, `round`, `count`, `total`, `page_time`.
- A valid message has a code from P1–P7 (main mode) or O1–O2, a mode `main` or `scene`, the right total for the mode, round 1 or 2 in main mode, a whole-number count from 1 to the total, and a time in the format above. Other messages are skipped (not written), but the answer is still `ok: true`, so the page does not send them again and again.
- Several pages writing at the same moment are handled with a script lock.
- Round 2 switch: the page sends a GET request to `PROGRESS_URL` with `?q=round2` (a simple GET, so no CORS preflight check is needed). The script's `doGet` reads cell B1 of the tab `settings` and answers `{ "ok": true, "round2_open": true }` or `false`. It only reads; the team lead makes the tab by hand. The page remembers the answer in browser local storage (`round2Open`) and keeps the last answer when the request fails.

Apps Script setup (from documentation and developer reports; checked by the team on a laptop and a phone):
- Deploy as a web app with "Execute as: Me", so the script writes to the team lead's Sheet.
- Access must allow visitors who are not signed in. In the manifest, `ANYONE` means any signed-in user, and `ANYONE_ANONYMOUS` means anyone, including visitors who aren't signed in (Google documentation). The deploy screen labels can differ from these names, so the team checks the manifest value. A quick check: open the `/exec` address in a private window; it must not ask to sign in.
- Anyone who finds the web app address could send fake rows. The script accepts only valid codes (P1–P7, O1–O2) and valid numbers.
- The page sends the message with `Content-Type: text/plain` and follows redirects. Apps Script does not answer the browser's CORS preflight check, so a request with `application/json` is blocked (developer reports, not Google documentation).
- After every code change, the script must be deployed again as a new version of the same deployment, so the web app address stays the same.
- Risk: one developer reported that this works on desktop browsers but is blocked on mobile Chrome. It must be tested on the phones.
- Risk: if a browser sends the message but cannot read the answer, the page sends the same messages again and the Sheet gets repeated rows. Check 6 in section 11 looks for this.

## 11. Checks before round 1 (on all 5 device pairs)

On each device pair:
1. Draw a few symbols. The device of each stroke is correct (mouse, stylus or finger).
2. The page does not scroll or zoom while drawing, and the line spacing is comfortable.
3. All three page styles appear, and none of them is saved in the strokes.
4. Both languages show correctly, and the saved data stays in English.
5. Close the page in the middle of a session and open it again: the start screen is pre-filled with the last choice, shows the number of saved drawings, the device pair is locked and the button says Continue; after Continue, the page continues from the last saved drawing. Also, with two person codes on the same browser, each code continues its own session.
6. Exactly one progress row appears in the Google Sheet after each drawing (no repeated rows), with the right count.
7. Round 2 cannot be chosen until the team lead opens it.
8. The JSON file downloads and opens correctly, and its size for a full round is noted.
9. The file contains every field listed in section 9.
10. The downloaded file can be uploaded to the Google Drive folder from this device.
11. Undo removes only the last stroke and the picture matches the remaining strokes. `undo_count` in the file is correct, and the first point of a saved drawing has time 0.
12. Device check, with `DEVICE_CHECK_BLOCKS` off and on: the message of section 7 appears after the stroke ends, never during it. Before the first saved drawing, a mismatch shows the reload text (off: Close button, stroke kept; on: only a Reload button, stroke not saved), and Reload shows the start screen again. After the first saved drawing, the warning with Close appears once. Also check that the pen of each pen device is reported as `stylus` and not as `finger`, before `DEVICE_CHECK_BLOCKS` is turned on.
13. Palm rejection, on the tablet with the pen: rest your palm on the screen while drawing with the pen. No palm line is drawn or saved, the pen strokes are recorded, and the device message does not appear. Then tap twice with a finger with no pen stroke between: the message about finger strokes appears and can be closed. The tap that ends a stroke never closes a message by accident.

## 12. Checks before the input-mode test set (on each device pair used for scene mode)

Use the code TEST (section 3) for checks 1–5, 8 and 9; nothing needs to be removed afterwards. Checks 6 and 7 need a saved session and progress rows, which TEST does not make: use the scene code of a team member who does not draw this set (one of P1–P5), then clear the site data of the browser and delete the test rows in the Sheet.
1. The step panel and the buttons fit the screen (on phones the buttons go on two lines), and the canvas does not change size while drawing.
2. Both languages show the steps correctly. A team member checks the Vietnamese steps and the scene guide.
3. Case 1: the countdown appears, nothing can be drawn while it runs, and step 3 starts at the end. In the file, the gap between the last point of step 1 and the first point of step 3 is at least 20 s.
4. Undo and Redo step: Undo goes back to an earlier step when the current step is empty; Redo step removes only the current step. `undo_count` is correct.
5. Case 8 with the pen and with a finger: nothing is drawn in step 3 before Lasso is pressed; the loop is dashed, saved in `lasso` and not in `strokes`. On the tablet with the pen, a resting palm does not draw a loop.
6. Close the page in the middle of a scene session and open it again: the start screen shows scene mode, the code and the number of saved canvases, and the session continues from the next canvas.
7. Exactly one progress row per canvas, with mode `scene` and total 88.
8. The scene file contains every field listed in section 9, and the strokes of each step have the true group of the table in section 8.
9. No zoom (section 7): a double tap on the step panel, the top bar and the buttons does not zoom the page, and a two-finger pinch does not zoom it either. Most important on the iPad.

## Sources

- MDN, PointerEvent.pointerType: https://developer.mozilla.org/en-US/docs/Web/API/PointerEvent/pointerType
- MDN, Storage quotas and eviction criteria: https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria
- Simo Ahava, WebKit 7-day cap on script-writable storage: https://simoahava.com/privacy/first-party-cookies-webkit-revisited
- Google, Apps Script web app manifest (access values): https://developers.google.com/apps-script/manifest/web-app-api-executable
- Google, Apps Script web apps: https://developers.google.com/apps-script/guides/web
- GreenFlux, sending JSON to an Apps Script web app (redirects, preflight): https://greenflux-blog.pages.dev/so-you-want-to-send-json-to-a-google-apps-script-web-app
- Better Sheets, doPost in Apps Script: https://bettersheets.co/explained/do-post
- WebKit blog, More Responsive Tapping on iOS (`touch-action: manipulation` turns off double-tap zoom for an element and its children): https://webkit.org/blog/5610/more-responsive-tapping-on-iOS/
