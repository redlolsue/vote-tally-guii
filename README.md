# Vote Tally (Project 1: Lab 1 upgrade)

A PyQt6 desktop app that upgrades the Lab 1 console vote counter into a GUI
built with Qt Designer. Voters enter their name and an 8-digit voter ID, pick
Laurent, Kwasi, or Jessica, and submit. Every vote is saved to `votes.csv`, so
the tally survives restarting the app, and each voter ID can vote only once.

**Status: in progress.** The base app works; the features under
"Still to build" are not done yet.

## What changed from the original Lab 1

| Original Lab 1 (console) | This version (PyQt6 GUI) |
| --- | --- |
| `v` / `x` vote menu typed at a prompt | Submit Vote and Exit buttons |
| `1` / `2` / `3` candidate menu | "Candidate Menu" radio buttons (`1: Laurent`, `2: Kwasi`, `3: Jessica`) |
| Anyone can vote any number of times | Name and 8-digit voter ID required; each ID can vote once |
| Votes are lost when the program ends | Every ballot is saved to `votes.csv` and reloaded at start-up |
| Totals shown only on exit | Live results: vote count bar per candidate and total |
| `Laurent – 1, Kwasi – 1, Jessica – 2, Total – 4` on exit | Same summary line shown live, and in a Final Results box on Exit |

## Still to build

| Feature | Where |
| --- | --- |
| Full name rules: 2-40 characters, starts with a letter, only letters, spaces, hyphens, apostrophes | `validate_voter_name` in `input_validator.py` |
| Each candidate's vote percentage | `get_vote_percentage` in `election.py` |
| Leader or tie message under the results | `get_leader_message` in `election.py` |
| Reset Election button, with confirmation | `reset_election` in `vote_controller.py`, plus new methods in `election.py` and `vote_storage.py` |

Each spot is marked with a `TODO (my part)` comment that describes what it needs to do.

## Running the app

Requires Python 3.10 or newer.

```
pip install -r requirements.txt
python main.py
```

`votes.csv` is created next to `main.py` the first time a vote is submitted.

## Project files

| File | Role |
| --- | --- |
| `main.py` | Entry point: creates the `QApplication` and shows the window |
| `vote_gui.ui` | The window layout, made in Qt Designer |
| `vote_gui.py` | Python code generated from `vote_gui.ui` by `pyuic6` (do not edit by hand) |
| `vote_controller.py` | Controller: connects buttons and inputs to the model and storage, updates the window |
| `election.py` | Model: `Election` class with the vote rules, tally, and summary |
| `voting_models.py` | `Person` base class, `Candidate` and `Voter` subclasses, and `Ballot` |
| `vote_storage.py` | `VoteStorage` class that reads and writes `votes.csv` |
| `input_validator.py` | Validation for the name and voter ID typed on the keyboard |
| `voting_errors.py` | Custom exception classes, all inheriting from `VotingError` |

After changing the layout in Qt Designer, regenerate the Python file:

```
pyuic6 vote_gui.ui -o vote_gui.py
```

## Input validation (so far)

| Field | Rule | Example error |
| --- | --- | --- |
| Full name | Required (more rules still to build) | "Full name is required." |
| Voter ID | Exactly 8 digits (0 to 9) | "Voter ID must be exactly 8 digits (you entered 5)." |
| Voter ID | Must not have voted already | "Voter ID 12345678 has already voted. Each voter can vote only once." |
| Candidate | One must be selected | "Please choose a candidate before submitting." |

Errors appear in red under the buttons, and the cursor moves to the field that
needs fixing.

## Error handling

- **Saving fails** (for example `votes.csv` is open in Excel): the vote is not
  counted, and a message asks the user to close the file and try again.
- **Bad rows in `votes.csv`** (hand-edited file, missing columns, invalid IDs,
  repeat votes): those rows are skipped and the user is told how many.
- **`votes.csv` cannot be read at all** (wrong columns, permission denied):
  voting is turned off and the reason is shown, so the file is not damaged further.
- **Anything unexpected** while submitting is caught and shown in a message box
  instead of crashing the app.

## Data format

`votes.csv` has one row per ballot:

```
voter_id,voter_name,candidate,timestamp
12345678,Jane Doe,Jessica,2026-12-02T14:05:31
```

## Object-oriented design

- **Inheritance:** `Candidate` and `Voter` both extend `Person`. All custom
  errors extend `VotingError`.
- **Data hiding:** attributes are private (`self.__votes`, `self.__voter_id`)
  and read through `@property` getters. A candidate's vote count can only change
  through `add_vote()` and `reset_votes()`.
- **Polymorphism:** `Candidate.__str__` returns `"Laurent – 2"`, which
  `Election.get_summary()` uses to build the Lab 1 output line.
- **MVC:** `vote_gui.py` is the view, `election.py` and `voting_models.py` are
  the model, and `vote_controller.py` is the controller.

## AI disclosure

The base code was drafted with Claude, an AI assistant from Anthropic. Files
that include AI-assisted code are marked with a comment at the top. The
features listed under "Still to build" are mine to write.
