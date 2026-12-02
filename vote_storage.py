"""Saving and loading ballots in a CSV file.

Each row is one ballot: voter_id, voter_name, candidate, timestamp
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import csv
import os
from datetime import datetime

from input_validator import validate_voter_id, validate_voter_name
from voting_errors import VoteStorageError, VotingError
from voting_models import Ballot, Voter

FIELD_NAMES = ["voter_id", "voter_name", "candidate", "timestamp"]
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


class VoteStorage:
    """Reads and writes ballots in a CSV file."""

    def __init__(self, file_path: str) -> None:
        """Create a storage object for one CSV file.

        :param file_path: Where the votes file is. It is created on the first save.
        """
        self.__file_path = file_path
        self.__file_name = os.path.basename(file_path)

    def load_ballots(self) -> tuple[list[Ballot], int]:
        """Read every valid ballot from the CSV file. Rows with bad data are skipped.

        :return: The valid ballots, and how many rows were skipped.
        :raises VoteStorageError: If the file cannot be read or has the wrong columns.
        """
        ballots = []
        skipped_rows = 0
        if not os.path.exists(self.__file_path):
            return ballots, skipped_rows

        try:
            with open(self.__file_path, "r", newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    return ballots, skipped_rows

                for field_name in FIELD_NAMES:
                    if field_name not in reader.fieldnames:
                        raise VoteStorageError(f"{self.__file_name} does not have the right columns. "
                                               "Fix or delete the file and restart the app.")

                for row in reader:
                    try:
                        ballots.append(self.__row_to_ballot(row))
                    except (ValueError, VotingError):
                        skipped_rows += 1
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise VoteStorageError(f"Could not read {self.__file_name}: {error}")

        return ballots, skipped_rows

    def save_ballot(self, ballot: Ballot) -> None:
        """Add one ballot to the end of the CSV file, creating the file if needed.

        :param ballot: The ballot to save.
        :raises VoteStorageError: If the file cannot be written.
        """
        try:
            write_header = not os.path.exists(self.__file_path) or os.path.getsize(self.__file_path) == 0
            with open(self.__file_path, "a", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=FIELD_NAMES)
                if write_header:
                    writer.writeheader()
                writer.writerow(self.__ballot_to_row(ballot))
        except OSError:
            raise VoteStorageError(f"Could not save the vote to {self.__file_name}. If the file is "
                                   "open in another program (such as Excel), close it and try again.")

    def __ballot_to_row(self, ballot: Ballot) -> dict[str, str]:
        """Turn a ballot into one CSV row.

        :param ballot: The ballot to convert.
        :return: The row, with one entry per column.
        """
        return {
            "voter_id": ballot.voter.voter_id,
            "voter_name": ballot.voter.name,
            "candidate": ballot.candidate_name,
            "timestamp": ballot.cast_at.strftime(TIME_FORMAT),
        }

    def __row_to_ballot(self, row: dict[str, str]) -> Ballot:
        """Turn one CSV row back into a ballot, checking every value.

        :param row: One row from the CSV file.
        :return: The ballot in that row.
        :raises VotingError: If the voter name or ID is not valid.
        :raises ValueError: If a value is missing or the timestamp is not valid.
        """
        for field_name in FIELD_NAMES:
            if row[field_name] is None:
                raise ValueError("The row is missing a value.")

        voter_id = validate_voter_id(row["voter_id"])
        voter_name = validate_voter_name(row["voter_name"])
        candidate_name = row["candidate"].strip()
        if candidate_name == "":
            raise ValueError("The candidate is blank.")
        cast_at = datetime.strptime(row["timestamp"].strip(), TIME_FORMAT)

        return Ballot(Voter(voter_name, voter_id), candidate_name, cast_at)
