"""Controller that connects the Qt Designer window to the voting logic."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from PyQt6.QtWidgets import QMainWindow, QMessageBox, QProgressBar

from election import Election
from input_validator import validate_voter_id, validate_voter_name
from vote_gui import Ui_MainWindow
from vote_storage import VoteStorage
from voting_errors import (DuplicateVoteError, InvalidVoterIdError, InvalidVoterNameError,
                           NoCandidateSelectedError, VoteStorageError, VotingError)
from voting_models import Voter

GREEN_TEXT = "color: green; font-weight: bold;"
RED_TEXT = "color: red; font-weight: bold;"


class VoteController(QMainWindow, Ui_MainWindow):
    """The main window. It collects votes, saves them, and shows the results."""

    def __init__(self, file_path: str) -> None:
        """Set up the window, connect the buttons, and load saved votes.

        :param file_path: The CSV file where votes are saved.
        """
        super().__init__()
        self.setupUi(self)

        self.__election = Election()
        self.__storage = VoteStorage(file_path)

        self.button_submit.clicked.connect(self.submit_vote)
        self.button_clear.clicked.connect(self.clear_form)
        self.button_reset.clicked.connect(self.reset_election)
        self.button_exit.clicked.connect(self.exit_application)
        self.input_voter_name.returnPressed.connect(self.input_voter_id.setFocus)
        self.input_voter_id.returnPressed.connect(self.submit_vote)

        self.__load_saved_votes()
        self.__update_results()

    def submit_vote(self) -> None:
        """Check the form, save the ballot to the file, then count it."""
        try:
            voter_name = validate_voter_name(self.input_voter_name.text())
            voter_id = validate_voter_id(self.input_voter_id.text())
            candidate_name = self.__get_selected_candidate()

            ballot = self.__election.create_ballot(Voter(voter_name, voter_id), candidate_name)
            self.__storage.save_ballot(ballot)
            self.__election.record_ballot(ballot)
        except VoteStorageError as error:
            self.__show_message(str(error), True)
            QMessageBox.critical(self, "Could Not Save Vote", str(error))
            return
        except VotingError as error:
            self.__show_message(str(error), True)
            self.__focus_field_for_error(error)
            return
        except Exception as error:
            self.__show_message("Something went wrong. Your vote was not counted.", True)
            QMessageBox.critical(self, "Unexpected Error", str(error))
            return

        self.__clear_inputs()
        self.__update_results()
        self.__show_message(f"Voted {candidate_name}. Thank you for voting!", False)

    def clear_form(self) -> None:
        """Empty the text boxes, uncheck the candidates, and clear the message."""
        self.__clear_inputs()
        self.label_status.clear()

    def reset_election(self) -> None:
        """Delete every saved vote and set the count back to zero (not built yet)."""
        # TODO (my part): build Reset Election.
        #   1. Ask "Are you sure?" with QMessageBox.question (Yes/No, default No),
        #      and stop if the answer is not Yes.
        #   2. Add a clear_ballots() method to VoteStorage that rewrites
        #      votes.csv with only the header row. Catch OSError and raise
        #      VoteStorageError, like save_ballot() does.
        #   3. Add a reset() method to Election that calls reset_votes() on
        #      every candidate and empties the list of voter IDs that voted.
        #   4. Call both here (storage first), then clear the form, update the
        #      results, and show a success message.
        self.__show_message("Reset Election is not built yet.", True)

    def exit_application(self) -> None:
        """Show the final results like the original lab did, then close the window."""
        QMessageBox.information(self, "Final Results", self.__election.get_summary())
        self.close()

    def __load_saved_votes(self) -> None:
        """Count every ballot saved in the CSV file.

        Bad rows and repeat votes are skipped, and the user is told how many.
        If the file cannot be read at all, voting is turned off so the file
        is not damaged further.
        """
        try:
            ballots, skipped_rows = self.__storage.load_ballots()
        except VoteStorageError as error:
            self.button_submit.setEnabled(False)
            self.button_reset.setEnabled(False)
            self.__show_message(f"{error} Voting is turned off.", True)
            return

        for ballot in ballots:
            try:
                self.__election.record_ballot(ballot)
            except VotingError:
                skipped_rows += 1

        if skipped_rows > 0:
            self.__show_message(f"{skipped_rows} row(s) in votes.csv were skipped "
                                "because of bad data or repeat votes.", True)

    def __get_selected_candidate(self) -> str:
        """Return the name of the checked candidate.

        :raises NoCandidateSelectedError: If no candidate is checked.
        """
        if self.radio_laurent.isChecked():
            return "Laurent"
        elif self.radio_kwasi.isChecked():
            return "Kwasi"
        elif self.radio_jessica.isChecked():
            return "Jessica"
        raise NoCandidateSelectedError("Please choose a candidate before submitting.")

    def __update_results(self) -> None:
        """Update the bars, total, leader, and summary line."""
        self.__update_bar(self.bar_laurent, "Laurent")
        self.__update_bar(self.bar_kwasi, "Kwasi")
        self.__update_bar(self.bar_jessica, "Jessica")
        self.label_total.setText(f"Total votes: {self.__election.total_votes}")
        self.label_leader.setText(self.__election.get_leader_message())
        self.label_summary.setText(self.__election.get_summary())

    def __update_bar(self, bar: QProgressBar, candidate_name: str) -> None:
        """Show one candidate's votes and percentage on their bar.

        :param bar: The candidate's progress bar.
        :param candidate_name: The candidate's name.
        """
        total_votes = self.__election.total_votes
        votes = self.__election.get_votes(candidate_name)
        percentage = self.__election.get_vote_percentage(candidate_name)

        if total_votes == 0:
            bar.setMaximum(1)
        else:
            bar.setMaximum(total_votes)
        bar.setValue(votes)
        bar.setFormat(f"{votes} ({percentage:.1f}%)")

    def __clear_inputs(self) -> None:
        """Empty both text boxes and uncheck every candidate.

        A radio button in a group can only be unchecked while auto-exclusive
        is off, so it is turned off for a moment.
        """
        self.input_voter_name.clear()
        self.input_voter_id.clear()
        for radio_button in [self.radio_laurent, self.radio_kwasi, self.radio_jessica]:
            radio_button.setAutoExclusive(False)
            radio_button.setChecked(False)
            radio_button.setAutoExclusive(True)
        self.input_voter_name.setFocus()

    def __focus_field_for_error(self, error: VotingError) -> None:
        """Move the cursor to the input that caused an error.

        :param error: The error that was raised.
        """
        if isinstance(error, InvalidVoterNameError):
            self.input_voter_name.setFocus()
            self.input_voter_name.selectAll()
        elif isinstance(error, InvalidVoterIdError) or isinstance(error, DuplicateVoteError):
            self.input_voter_id.setFocus()
            self.input_voter_id.selectAll()
        elif isinstance(error, NoCandidateSelectedError):
            self.radio_laurent.setFocus()

    def __show_message(self, message: str, is_error: bool) -> None:
        """Show a message under the buttons, red for errors and green otherwise.

        :param message: The text to show.
        :param is_error: True if the message is an error.
        """
        if is_error:
            self.label_status.setStyleSheet(RED_TEXT)
        else:
            self.label_status.setStyleSheet(GREEN_TEXT)
        self.label_status.setText(message)
