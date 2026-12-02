"""Data classes for the people and ballots in an election.

Person is the base class. Candidate and Voter inherit from it, so both get a
validated, private name without repeating that code. A Ballot records which
voter chose which candidate, and when.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import datetime


class Person:
    """A person taking part in the election, identified by name."""

    def __init__(self, name: str) -> None:
        """Create a person.

        :param name: The person's name. Surrounding whitespace is removed.
        :raises ValueError: If the name is empty.
        """
        self.__name: str = ""
        self.name = name

    @property
    def name(self) -> str:
        """Return the person's name."""
        return self.__name

    @name.setter
    def name(self, new_name: str) -> None:
        """Set the person's name.

        :param new_name: The new name. Surrounding whitespace is removed.
        :raises ValueError: If the name is empty after stripping.
        """
        cleaned_name = new_name.strip()
        if not cleaned_name:
            raise ValueError("A name cannot be empty.")
        self.__name = cleaned_name

    def __str__(self) -> str:
        """Return the person's name as their text form."""
        return self.__name


class Candidate(Person):
    """A person running in the election, who keeps a running vote count."""

    def __init__(self, name: str) -> None:
        """Create a candidate with zero votes.

        :param name: The candidate's name.
        """
        super().__init__(name)
        self.__votes: int = 0

    @property
    def votes(self) -> int:
        """Return how many votes this candidate has received."""
        return self.__votes

    def add_vote(self) -> None:
        """Add one vote to this candidate's total."""
        self.__votes += 1

    def reset_votes(self) -> None:
        """Set this candidate's vote total back to zero."""
        self.__votes = 0

    def __str__(self) -> str:
        """Return the candidate in the original Lab 1 format, e.g. "Laurent – 2"."""
        return f"{self.name} – {self.__votes}"


class Voter(Person):
    """A person casting a ballot, identified by a unique voter ID."""

    def __init__(self, name: str, voter_id: str) -> None:
        """Create a voter.

        :param name: The voter's full name (already validated).
        :param voter_id: The voter's 8-digit ID (already validated).
        """
        super().__init__(name)
        self.__voter_id: str = voter_id

    @property
    def voter_id(self) -> str:
        """Return the voter's ID. It is read-only once the voter is created."""
        return self.__voter_id

    def __str__(self) -> str:
        """Return the voter as "Name (ID)"."""
        return f"{self.name} ({self.__voter_id})"


class Ballot:
    """One vote: which voter chose which candidate, and when."""

    def __init__(self, voter: Voter, candidate_name: str,
                 cast_at: datetime | None = None) -> None:
        """Create a ballot.

        :param voter: The voter who cast this ballot.
        :param candidate_name: The name of the chosen candidate.
        :param cast_at: When the ballot was cast. Defaults to the current time.
        """
        self.__voter: Voter = voter
        self.__candidate_name: str = candidate_name
        self.__cast_at: datetime = cast_at if cast_at is not None else datetime.now()

    @property
    def voter(self) -> Voter:
        """Return the voter who cast this ballot."""
        return self.__voter

    @property
    def candidate_name(self) -> str:
        """Return the name of the candidate this ballot is for."""
        return self.__candidate_name

    @property
    def cast_at(self) -> datetime:
        """Return the date and time the ballot was cast."""
        return self.__cast_at
