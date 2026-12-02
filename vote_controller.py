"""Controller that connects the Qt Designer window to the voting logic.

This is the controller in MVC: it reads what the user typed or clicked in the
window (the view, from vote_gui.py), passes it to the Election model and the
VoteStorage, then updates the window with the results.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from pathlib import Path

from PyQt6.QtWidgets import QMainWindow, QMessageBox, QProgressBar, QRadioButton

from election import Election
from input_validator import validate_voter_id, validate_voter_name
from vote_gui import Ui_MainWindow
from vote_storage import VoteStorage
from voting_errors import (DuplicateVoteError, InvalidVoterIdError, InvalidVoterNameError,
                           NoCandidateSelectedError, VoteStorageError, VotingError)
from voting_models import Voter

SUCCESS_STYLE: str = "color: #1e7b34; font-weight: bold;"
ERROR_STYLE: str = "color: #c0392b; font-weight: bold;"


class VoteController(QMainWindow, Ui_MainWindow):
    """Main window: collects votes, saves them, and shows the live tally."""

    def __init__(self, data_file_path: Path) -> None:
        """Build the window, connect the buttons, and load any saved votes.

        :param data_file_path: The CSV file where votes are stored.
        """
        super().__init__()
        self.setupUi(self)

        self.__election: Election = Election()
        self.__storage: VoteStorage = VoteStorage(data_file_path)

        # Match each candidate name to its widgets, so the rest of the code can
        # loop over candidates instead of repeating itself three times.
        self.__candidate_buttons: dict[str, QRadioButton] = {
            "Laurent": self.radio_laurent,
            "Kwasi": self.radio_kwasi,
            "Jessica": self.radio_jessica,
        }
        self.__result_bars: dict[str, QProgressBar] = {
            "Laurent": self.bar_laurent,
            "Kwasi": self.bar_kwasi,
            "Jessica": self.bar_jessica,
        }

        self.button_submit.clicked.connect(self.submit_vote)
        self.button_clear.clicked.connect(self.clear_form)
        self.button_reset.clicked.connect(self.reset_election)
        self.button_exit.clicked.connect(self.exit_application)
        # Pressing Enter moves from the name box to the ID box, then submits.
        self.input_voter_name.returnPressed.connect(self.input_voter_id.setFocus)
        self.input_voter_id.returnPressed.connect(self.submit_vote)

        self.__load_saved_votes()
        self.__refresh_results()

    def submit_vote(self) -> None:
        """Validate the form, save the ballot to the CSV file, then count it."""
        try:
            voter_name = validate_voter_name(self.input_voter_name.text())
            voter_id = validate_voter_id(self.input_voter_id.text())
            candidate_name = self.__get_selected_candidate()

            ballot = self.__election.create_ballot(Voter(voter_name, voter_id), candidate_name)
            # Save first, then count: if saving fails, the tally stays correct.
            self.__storage.save_ballot(ballot)
            self.__election.record_ballot(ballot)
        except VoteStorageError as error:
            self.__show_status(str(error), is_error=True)
            QMessageBox.critical(self, "Could Not Save Vote", str(error))
            return
        except VotingError as error:
            self.__show_status(str(error), is_error=True)
            self.__focus_field_for_error(error)
            return
        except Exception as error:  # Last-resort safety net.
            # PyQt6 closes the whole app if an exception escapes a button
            # handler, so any unexpected error is reported here instead.
            self.__show_status("An unexpected error occurred. Your vote was not counted.",
                               is_error=True)
            QMessageBox.critical(self, "Unexpected Error", f"{type(error).__name__}: {error}")
            return

        self.__clear_inputs()
        self.__refresh_results()
        self.__show_status(f"Voted {candidate_name}. Thank you for voting!", is_error=False)

    def clear_form(self) -> None:
        """Empty the name and ID boxes, clear the candidate choice and status message."""
        self.__clear_inputs()
        self.label_status.clear()

    def reset_election(self) -> None:
        """Delete every saved vote and set the tally back to zero (not built yet)."""
        # TODO (my part): build Reset Election.
        #   1. Ask "Are you sure?" with QMessageBox.question (Yes/No, default No),
        #      and stop if the answer is not Yes.
        #   2. Add a clear_ballots() method to VoteStorage that rewrites
        #      votes.csv with only the header row. Catch OSError and raise
        #      VoteStorageError, like save_ballot() does.
        #   3. Add a reset() method to Election that calls reset_votes() on
        #      every candidate and empties the set of voter IDs that voted.
        #   4. Call both here (storage first), then clear the form, refresh the
        #      results, and show a success message.
        self.__show_status("Reset Election is not built yet.", is_error=True)

    def exit_application(self) -> None:
        """Show the final tally (like the original lab's exit option), then close."""
        QMessageBox.information(self, "Final Results", self.__election.get_summary())
        self.close()

    def __load_saved_votes(self) -> None:
        """Count every ballot already saved in the CSV file.

        Invalid rows and repeat votes from the same ID are skipped, and the user
        is told how many. If the file cannot be read at all, voting is turned
        off so the file is not made worse.
        """
        try:
            ballots, skipped_rows = self.__storage.load_ballots()
        except VoteStorageError as error:
            self.button_submit.setEnabled(False)
            self.button_reset.setEnabled(False)
            self.__show_status(f"{error} Voting is turned off.", is_error=True)
            return

        for ballot in ballots:
            try:
                self.__election.record_ballot(ballot)
            except VotingError:
                skipped_rows += 1

        if skipped_rows > 0:
            row_word = "row was" if skipped_rows == 1 else "rows were"
            self.__show_status(
                f"{skipped_rows} {row_word} skipped in {self.__storage.file_path.name} "
                "because of invalid data or repeat votes.",
                is_error=True,
            )

    def __get_selected_candidate(self) -> str:
        """Return the name of the candidate whose radio button is checked.

        :raises NoCandidateSelectedError: If no candidate is selected.
        """
        for candidate_name, radio_button in self.__candidate_buttons.items():
            if radio_button.isChecked():
                return candidate_name
        raise NoCandidateSelectedError("Please choose a candidate before submitting.")

    def __refresh_results(self) -> None:
        """Update the progress bars, totals, leader, and summary from the model."""
        total_votes = self.__election.total_votes
        for candidate in self.__election.candidates:
            result_bar = self.__result_bars[candidate.name]
            # The bar's maximum is the total, so its fill shows the vote share.
            result_bar.setRange(0, max(total_votes, 1))
            result_bar.setValue(candidate.votes)
            percentage = self.__election.get_vote_percentage(candidate.name)
            result_bar.setFormat(f"{candidate.votes} ({percentage:.1f}%)")

        self.label_total.setText(f"Total votes: {total_votes}")
        self.label_leader.setText(self.__election.get_leader_message())
        self.label_summary.setText(self.__election.get_summary())

    def __clear_inputs(self) -> None:
        """Empty both text boxes, uncheck every candidate, and focus the name box."""
        self.input_voter_name.clear()
        self.input_voter_id.clear()
        # Radio buttons in a group cannot be unchecked while auto-exclusive is
        # on, so it is turned off for a moment.
        for radio_button in self.__candidate_buttons.values():
            radio_button.setAutoExclusive(False)
            radio_button.setChecked(False)
            radio_button.setAutoExclusive(True)
        self.input_voter_name.setFocus()

    def __focus_field_for_error(self, error: VotingError) -> None:
        """Move the cursor to the input that caused the error and highlight it.

        :param error: The validation error that was raised.
        """
        if isinstance(error, InvalidVoterNameError):
            self.input_voter_name.setFocus()
            self.input_voter_name.selectAll()
        elif isinstance(error, (InvalidVoterIdError, DuplicateVoteError)):
            self.input_voter_id.setFocus()
            self.input_voter_id.selectAll()
        elif isinstance(error, NoCandidateSelectedError):
            self.radio_laurent.setFocus()

    def __show_status(self, message: str, is_error: bool) -> None:
        """Show a message under the vote buttons, red for errors, green otherwise.

        :param message: The text to show.
        :param is_error: True to style the message as an error.
        """
        self.label_status.setStyleSheet(ERROR_STYLE if is_error else SUCCESS_STYLE)
        self.label_status.setText(message)
