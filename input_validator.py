"""Validation for text the user types on the keyboard.

Each function strips and checks one field, then either returns the cleaned
value or raises a specific VotingError subclass with a message that can be
shown directly to the user.
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import string

from voting_errors import InvalidVoterIdError, InvalidVoterNameError

VOTER_ID_LENGTH: int = 8


def validate_voter_id(raw_voter_id: str) -> str:
    """Check that a voter ID is exactly eight digits.

    :param raw_voter_id: The voter ID as typed by the user.
    :return: The voter ID with surrounding whitespace removed.
    :raises InvalidVoterIdError: If the ID is empty, has non-digit characters,
        or is not exactly eight digits long.
    """
    voter_id = raw_voter_id.strip()

    if not voter_id:
        raise InvalidVoterIdError("Voter ID is required.")

    # string.digits is only "0123456789"; str.isdigit() would also accept
    # characters such as "²", which should not count as a valid ID.
    if not all(character in string.digits for character in voter_id):
        raise InvalidVoterIdError("Voter ID must contain digits only (0-9).")

    if len(voter_id) != VOTER_ID_LENGTH:
        raise InvalidVoterIdError(
            f"Voter ID must be exactly {VOTER_ID_LENGTH} digits "
            f"(you entered {len(voter_id)})."
        )

    return voter_id


def validate_voter_name(raw_voter_name: str) -> str:
    """Check that a voter's name is filled in and valid.

    :param raw_voter_name: The name as typed by the user.
    :return: The cleaned-up name.
    :raises InvalidVoterNameError: If the name is not valid.
    """
    voter_name = raw_voter_name.strip()

    if not voter_name:
        raise InvalidVoterNameError("Full name is required.")

    # TODO (my part): add the rest of the name rules. Each one should raise
    # InvalidVoterNameError with a clear message:
    #   - collapse extra spaces between words ("Jane    Doe" -> "Jane Doe")
    #   - the name must be 2 to 40 characters long
    #   - the name must start with a letter
    #   - only letters, spaces, hyphens (-), and apostrophes (') are allowed
    return voter_name
