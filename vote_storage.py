"""Saving and loading ballots in a CSV file.

The file has one row per ballot with these columns:
voter_id, voter_name, candidate, timestamp

Any problem with the file itself (missing permissions, file open in Excel,
unreadable contents) is turned into a VoteStorageError, so the controller only
has one storage error type to handle.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import csv
from datetime import datetime
from pathlib import Path

from input_validator import validate_voter_id, validate_voter_name
from voting_errors import VoteStorageError, VotingError
from voting_models import Ballot, Voter

CSV_FIELD_NAMES: tuple[str, ...] = ("voter_id", "voter_name", "candidate", "timestamp")


class VoteStorage:
    """Read and write ballots in a CSV file."""

    def __init__(self, file_path: Path) -> None:
        """Create a storage object for one CSV file.

        The file does not need to exist yet; it is created on the first save.

        :param file_path: Where the votes CSV file lives.
        """
        self.__file_path: Path = file_path

    @property
    def file_path(self) -> Path:
        """Return the path of the CSV file."""
        return self.__file_path

    def load_ballots(self) -> tuple[list[Ballot], int]:
        """Read every valid ballot from the CSV file.

        Rows with missing or invalid data are skipped and counted rather than
        stopping the whole load.

        :return: A tuple of (valid ballots, number of rows skipped).
        :raises VoteStorageError: If the file cannot be opened or read, or its
            header row does not have the expected columns.
        """
        if not self.__file_path.exists():
            return [], 0

        ballots: list[Ballot] = []
        skipped_rows = 0
        try:
            # "utf-8-sig" also reads files that Excel saved with a byte-order mark.
            with self.__file_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    return [], 0  # The file is empty.
                if not set(CSV_FIELD_NAMES).issubset(reader.fieldnames):
                    raise VoteStorageError(
                        f"{self.__file_path.name} does not have the expected columns "
                        f"({', '.join(CSV_FIELD_NAMES)}). Fix or remove the file and "
                        "restart the app."
                    )
                for row in reader:
                    try:
                        ballots.append(self.__row_to_ballot(row))
                    except (ValueError, VotingError):
                        skipped_rows += 1
        except (OSError, csv.Error, UnicodeDecodeError) as error:
            raise VoteStorageError(
                f"Could not read {self.__file_path.name}: {error}"
            ) from error

        return ballots, skipped_rows

    def save_ballot(self, ballot: Ballot) -> None:
        """Add one ballot to the end of the CSV file, creating it if needed.

        :param ballot: The ballot to save.
        :raises VoteStorageError: If the file cannot be written.
        """
        try:
            needs_header = (not self.__file_path.exists()
                            or self.__file_path.stat().st_size == 0)
            with self.__file_path.open("a", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELD_NAMES)
                if needs_header:
                    writer.writeheader()
                writer.writerow(self.__ballot_to_row(ballot))
        except OSError as error:
            raise VoteStorageError(
                f"Could not save the vote to {self.__file_path.name}. If the file is "
                "open in another program (such as Excel), close it and try again."
            ) from error

    @staticmethod
    def __ballot_to_row(ballot: Ballot) -> dict[str, str]:
        """Convert a ballot into a dictionary for csv.DictWriter.

        :param ballot: The ballot to convert.
        :return: One CSV row, keyed by column name.
        """
        return {
            "voter_id": ballot.voter.voter_id,
            "voter_name": ballot.voter.name,
            "candidate": ballot.candidate_name,
            "timestamp": ballot.cast_at.isoformat(timespec="seconds"),
        }

    @staticmethod
    def __row_to_ballot(row: dict[str, str]) -> Ballot:
        """Convert one CSV row back into a ballot, checking every field.

        The same validation used for keyboard input is applied here, because
        the CSV file could have been edited by hand.

        :param row: One row from csv.DictReader.
        :return: The ballot described by the row.
        :raises VotingError: If the voter name or ID is invalid.
        :raises ValueError: If the candidate is blank or the timestamp is invalid.
        """
        # "or ''" handles short rows, where DictReader fills missing columns with None.
        voter_id = validate_voter_id(row.get("voter_id") or "")
        voter_name = validate_voter_name(row.get("voter_name") or "")
        candidate_name = (row.get("candidate") or "").strip()
        if not candidate_name:
            raise ValueError("The candidate column is blank.")
        cast_at = datetime.fromisoformat((row.get("timestamp") or "").strip())
        return Ballot(Voter(voter_name, voter_id), candidate_name, cast_at)
