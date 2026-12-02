"""The Election class: the candidates, who has voted, and the vote count."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from voting_errors import DuplicateVoteError, UnknownCandidateError
from voting_models import Ballot, Candidate, Voter

CANDIDATE_NAMES = ["Laurent", "Kwasi", "Jessica"]


class Election:
    """Keeps track of the candidates and votes, and allows one vote per voter ID."""

    def __init__(self) -> None:
        """Create an election with the three candidates and no votes."""
        self.__candidates = {}
        for name in CANDIDATE_NAMES:
            self.__candidates[name] = Candidate(name)
        self.__voter_ids_that_voted = []

    @property
    def total_votes(self) -> int:
        """Return the total number of votes for all candidates."""
        total = 0
        for candidate in self.__candidates.values():
            total += candidate.votes
        return total

    def get_votes(self, candidate_name: str) -> int:
        """Return how many votes one candidate has.

        :param candidate_name: The candidate's name.
        """
        candidate = self.__candidates[candidate_name]
        return candidate.votes

    def has_voted(self, voter_id: str) -> bool:
        """Return True if this voter ID has already voted.

        :param voter_id: The voter ID to check.
        """
        return voter_id in self.__voter_ids_that_voted

    def create_ballot(self, voter: Voter, candidate_name: str) -> Ballot:
        """Check that a vote is allowed and make a ballot for it.

        The ballot is not counted yet. The controller saves it to the file
        first, then calls record_ballot().

        :param voter: The voter casting the ballot.
        :param candidate_name: The name of the chosen candidate.
        :return: The new ballot.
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
        self.__voter_ids_that_voted.append(ballot.voter.voter_id)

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
        """Return the vote count in the Lab 1 format.

        Example: "Laurent – 1, Kwasi – 1, Jessica – 2, Total – 4"
        """
        summary = ""
        for candidate in self.__candidates.values():
            summary += str(candidate) + ", "
        summary += f"Total – {self.total_votes}"
        return summary

    def __check_ballot_is_allowed(self, voter_id: str, candidate_name: str) -> None:
        """Raise an error if this voter may not vote for this candidate.

        :param voter_id: The ID of the voter.
        :param candidate_name: The name of the chosen candidate.
        :raises UnknownCandidateError: If the candidate is not in this election.
        :raises DuplicateVoteError: If this voter ID has already voted.
        """
        if candidate_name not in self.__candidates:
            raise UnknownCandidateError(f"'{candidate_name}' is not a candidate in this election.")
        if self.has_voted(voter_id):
            raise DuplicateVoteError(f"Voter ID {voter_id} has already voted. "
                                     "Each voter can vote only once.")
