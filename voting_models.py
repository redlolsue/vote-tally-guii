"""Classes for the people and ballots in an election."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from datetime import datetime


class Person:
    """A person in the election, identified by name."""

    def __init__(self, name: str) -> None:
        """Create a person.

        :param name: The person's name.
        :raises ValueError: If the name is blank.
        """
        self.__name = ""
        self.name = name

    @property
    def name(self) -> str:
        """Return the person's name."""
        return self.__name

    @name.setter
    def name(self, new_name: str) -> None:
        """Change the person's name.

        :param new_name: The new name.
        :raises ValueError: If the name is blank.
        """
        new_name = new_name.strip()
        if new_name == "":
            raise ValueError("A name cannot be blank.")
        self.__name = new_name

    def __str__(self) -> str:
        """Return the person's name."""
        return self.__name


class Candidate(Person):
    """A person running in the election. Keeps a vote count."""

    def __init__(self, name: str) -> None:
        """Create a candidate with zero votes.

        :param name: The candidate's name.
        """
        super().__init__(name)
        self.__votes = 0

    @property
    def votes(self) -> int:
        """Return how many votes this candidate has."""
        return self.__votes

    def add_vote(self) -> None:
        """Add one vote for this candidate."""
        self.__votes += 1

    def reset_votes(self) -> None:
        """Set this candidate's votes back to zero."""
        self.__votes = 0

    def __str__(self) -> str:
        """Return the candidate in the Lab 1 format, for example "Laurent – 2"."""
        return f"{self.name} – {self.__votes}"


class Voter(Person):
    """A person voting in the election. Has a voter ID."""

    def __init__(self, name: str, voter_id: str) -> None:
        """Create a voter.

        :param name: The voter's full name.
        :param voter_id: The voter's 8-digit ID.
        """
        super().__init__(name)
        self.__voter_id = voter_id

    @property
    def voter_id(self) -> str:
        """Return the voter's ID."""
        return self.__voter_id

    def __str__(self) -> str:
        """Return the voter as "Name (ID)"."""
        return f"{self.name} ({self.__voter_id})"


class Ballot:
    """One vote: which voter chose which candidate, and when."""

    def __init__(self, voter: Voter, candidate_name: str, cast_at: datetime | None = None) -> None:
        """Create a ballot.

        :param voter: The voter who cast the ballot.
        :param candidate_name: The name of the chosen candidate.
        :param cast_at: When the ballot was cast. Uses the current time if not given.
        """
        if cast_at is None:
            cast_at = datetime.now()
        self.__voter = voter
        self.__candidate_name = candidate_name
        self.__cast_at = cast_at

    @property
    def voter(self) -> Voter:
        """Return the voter who cast this ballot."""
        return self.__voter

    @property
    def candidate_name(self) -> str:
        """Return the name of the chosen candidate."""
        return self.__candidate_name

    @property
    def cast_at(self) -> datetime:
        """Return when the ballot was cast."""
        return self.__cast_at
