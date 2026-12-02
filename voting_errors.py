"""Custom exceptions for the Vote Tally app."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).


class VotingError(Exception):
    """Base class for every expected error in the voting app."""


class InvalidVoterNameError(VotingError):
    """Raised when the voter's name is not valid."""


class InvalidVoterIdError(VotingError):
    """Raised when the voter ID is not valid."""


class NoCandidateSelectedError(VotingError):
    """Raised when the voter submits without choosing a candidate."""


class UnknownCandidateError(VotingError):
    """Raised when a ballot names someone who is not a candidate."""


class DuplicateVoteError(VotingError):
    """Raised when a voter ID that already voted tries to vote again."""


class VoteStorageError(VotingError):
    """Raised when the votes file cannot be read or written."""
