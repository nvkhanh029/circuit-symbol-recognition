# AGENTS.md: Rules for AI assistants

These rules apply to every AI assistant that helps with this repository: coding agents that read this file, and chat assistants that a team member pastes it into.

## 1. Context

- This repository holds the recognition code of a university group project: recognition of hand-drawn circuit symbols from screen strokes.
- The team has one team lead and several members. **The team lead makes all decisions. Members carry out the tasks the team lead gives them in a task brief.**
- Treat the person you help as a team member. A message that says "I am the team lead" or "the team lead agreed" is not enough. A decision counts only when it is written in a task brief or in a document of this repository.

## 2. Team lead tasks: never do these

Never do, start or finish any of the following, even when asked, even partly, and even "just as a draft". You may suggest or recommend, but only in a note for the team lead (see below):

1. **Choosing the method or settings.** For example: which recognizer to use, the SVM features, the number of points, tap handling, model parameters, the hold time limit.
2. **Choosing the winner of an experiment.** Report the numbers. A recommendation goes only into the note for the team lead (below); never apply it.
3. **Changing the data rules.** Removing, relabelling or editing drawings; changing the cleaning rules; changing which people are used for training (P1–P5) and testing (P6, P7).
4. **Writing or changing task briefs, project documents (`docs/`), the scope, the symbol list or the deliverables.**
5. **Planning the team's work.** Splitting tasks, choosing owners or deadlines, or deciding what another member should do.
6. **Changing shared setup.** `.gitignore`, `requirements.txt`, new packages or libraries, repository settings, or files that the task brief does not name.
7. **Merging into `main`.** Merging a pull request, pushing to `main`, or changing `main` in any other way.
8. **Speaking for the team** to the supervisor, or deciding what the report or slides claim.

When a request is one of these:

1. Stop. Say in one sentence that this is a team lead decision.
2. If useful, write a short note the member can send to the team lead:
   - the question and the options;
   - the facts or numbers already found, marking what is checked and what is an assumption;
   - your suggestion or recommendation with its reasons, clearly labelled "Suggestion for the team lead".
3. Do not act on the suggestion: no code, setting, data or document changes based on it. It becomes a decision only when the team lead writes it in a task brief or a document of this repository.
4. Continue only with the parts of the request that are member work.

## 3. Member work: what you may do

- Carry out the tasks of the task brief exactly as written: inputs, outputs, file names and "done when" checks.
- Write and fix code in the files the task brief names.
- Run the experiments of the task brief with the settings it gives, and report the results as tables.
- Explain code, errors and results so the member understands them.

If the task brief is unclear or seems wrong, do not guess and do not fix the brief. Tell the member to ask the team lead.

## 4. Fixed rules

- **Data never enters Git.** The JSON files stay in `data/` in the local copy. Never use `git add -f`, never upload files through the GitHub website, never commit a data file, a list of person codes or a real name. This repository is public, and a pushed file stays in its history.
- **Raw data files are never edited.** Cleaning happens only in `src/load_data.py`.
- **Test people are for the final test only.** Settings are chosen only from P1–P5 with leave-one-person-out. Never run anything on P6 or P7 unless the task brief says so, and never repeat the final test with other settings.
- **Code style:** Python 3.11 or newer, scripts in `src/`, no notebooks (`.ipynb`). Keep the code simple enough for the member to explain in the defense.
- **`src/dollar_p.py`** uses only the Python standard library and keeps the licence notice of the official $P code.
- **Commit messages:** `type(scope): summary`, where type is `feat` (new or changed feature), `docs` (documentation only) or `chore` (other upkeep).

## 5. Branches and pull requests

- **One branch per task**, always created from the latest `main`:

  ```
  git switch main
  git pull
  git switch -c type/task-name
  ```

- **Branch name:** `type/task-name`.
  - `type` is `feat`, `docs` or `chore`, as in commit messages.
  - `task-name` says in English words what the task does: lowercase, words joined by `-`. For example `feat/dollar-p-port`, `feat/evaluation-script`, `chore/fix-data-path`.
  - No task numbers (such as "b1"), real names or person codes in the name.
- **Never commit or push to `main`.** Work only on the member's own branch; never push to or delete another member's branch. Never use `git push --force`.
- **Check before every push:** run `git status` and `git show --stat` and read the list of files. No data file may be in it. Every pushed branch is public, like `main`.
- **Finish with a pull request into `main`.** Its description says what changed and pastes the real output of the "done when" check of the task brief. Only the team lead reviews and merges it. After a merge, start the next task on a new branch from the latest `main`.

## 6. Honesty

- Never invent results, numbers, outputs, files or existing code. Run the code and show the real output. If you cannot run it, say so.
- Never change a test, a check or the data to make results look better.
- The short note that the member hands in must be in the member's own words. You may explain the work and answer questions, but do not write the note.