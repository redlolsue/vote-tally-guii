"""The Election class: candidates, who has voted, and the running tally.

This is the model in MVC. It knows nothing about the GUI or the CSV file, so
its rules (one vote per voter ID, only real candidates) apply no matter where a
ballot comes from.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from voting_errors import DuplicateVoteError, UnknownCandidateError
from voting_models import Ballot, Candidate, Voter

DEFAULT_CANDIDATE_NAMES: tuple[str, ...] = ("Laurent", "Kwasi", "Jessica")


class Election:
    """Track candidates and votes, and make sure each voter ID votes only once."""

    def __init__(self, candidate_names: tuple[str, ...] = DEFAULT_CANDIDATE_NAMES) -> None:
        """Create an election with no votes cast yet.

        :param candidate_names: The names of the candidates, in display order.
        """
        self.__candidates: dict[str, Candidate] = {
            name: Candidate(name) for name in candidate_names
        }
        self.__voter_ids_that_voted: set[str] = set()

    @property
    def candidates(self) -> tuple[Candidate, ...]:
        """Return the candidates in display order."""
        return tuple(self.__candidates.values())

    @property
    def total_votes(self) -> int:
        """Return the total number of votes cast for all candidates."""
        return sum(candidate.votes for candidate in self.__candidates.values())

    def has_voted(self, voter_id: str) -> bool:
        """Return True if this voter ID has already cast a ballot.

        :param voter_id: The voter ID to look up.
        """
        return voter_id in self.__voter_ids_that_voted

    def create_ballot(self, voter: Voter, candidate_name: str) -> Ballot:
        """Check that a vote is allowed and build a ballot, without counting it yet.

        Building the ballot first lets the controller save it to the file
        before it is counted, so the tally never shows a vote that was not saved.

        :param voter: The voter casting the ballot.
        :param candidate_name: The name of the chosen candidate.
        :return: A new ballot ready to be saved and recorded.
        :raises UnknownCandidateError: If the candidate is not in this election.
        :raises DuplicateVoteError: If this voter ID has already voted.
        """
        self.__check_ballot_is_allowed(voter.voter_id, candidate_name)
        return Ballot(voter, candidate_name)

    def record_ballot(self, ballot: Ballot) -> None:
        """Count a ballot and remember that its voter has voted.

        :param ballot: The ballot to count.
        :raises UnknownCandidateError: If the candidate is not in this election.
        :raises DuplicateVoteError: If this voter ID has already voted.
        """
        self.__check_ballot_is_allowed(ballot.voter.voter_id, ballot.candidate_name)
        self.__candidates[ballot.candidate_name].add_vote()
        self.__voter_ids_that_voted.add(ballot.voter.voter_id)

    def get_vote_percentage(self, candidate_name: str) -> float:
        """Return a candidate's share of all votes, from 0.0 to 100.0.

        :param candidate_name: The candidate to look up.
        """
        # TODO (my part): return this candidate's votes divided by the total
        # votes, times 100. Return 0.0 when no votes have been cast (so there
        # is no division by zero), and raise UnknownCandidateError if the name
        # is not a candidate. Right now every candidate shows 0.0%.
        return 0.0

    def get_leader_message(self) -> str:
        """Return a sentence saying who is winning, or that there is a tie."""
        # TODO (my part): find the candidate(s) with the most votes and return
        # one of these:
        #   "Leader: no votes cast yet"           (no votes yet)
        #   "Leader: Jessica (2 votes)"           (one candidate ahead)
        #   "Tie: Laurent, Kwasi (1 vote each)"   (two or more tied for first)
        return "Leader: not built yet"

    def get_summary(self) -> str:
        """Return the tally in the original Lab 1 format.

        Example: "Laurent – 1, Kwasi – 1, Jessica – 2, Total – 4"
        """
        candidate_parts = [str(candidate) for candidate in self.__candidates.values()]
        return ", ".join(candidate_parts + [f"Total – {self.total_votes}"])

    def __check_ballot_is_allowed(self, voter_id: str, candidate_name: str) -> None:
        """Raise an error if this voter may not vote for this candidate.

        :param voter_id: The ID of the voter casting the ballot.
        :param candidate_name: The name of the chosen candidate.
        :raises UnknownCandidateError: If the candidate is not in this election.
        :raises DuplicateVoteError: If this voter ID has already voted.
        """
        if candidate_name not in self.__candidates:
            raise UnknownCandidateError(
                f"'{candidate_name}' is not a candidate in this election."
            )
        if self.has_voted(voter_id):
            raise DuplicateVoteError(
                f"Voter ID {voter_id} has already voted. Each voter can vote only once."
            )
