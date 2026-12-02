"""Custom exceptions for the Vote Tally application.

Every error the app expects to happen (bad keyboard input, a second vote from
the same voter, a CSV file that cannot be read or written) has its own class.
They all inherit from VotingError, so the controller can catch any of them with
a single ``except VotingError`` block, or catch a specific one when it needs to
react differently.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).


class VotingError(Exception):
    """Base class for every expected error in the voting application."""


class InvalidVoterNameError(VotingError):
    """Raised when the voter's name typed on the keyboard is not valid."""


class InvalidVoterIdError(VotingError):
    """Raised when the voter ID typed on the keyboard is not valid."""


class NoCandidateSelectedError(VotingError):
    """Raised when the voter submits without choosing a candidate."""


class UnknownCandidateError(VotingError):
    """Raised when a ballot names a candidate who is not in the election."""


class DuplicateVoteError(VotingError):
    """Raised when a voter ID that has already voted tries to vote again."""


class VoteStorageError(VotingError):
    """Raised when the votes file cannot be read from or written to."""
