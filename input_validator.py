"""Checks for the name and voter ID typed on the keyboard."""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

from voting_errors import InvalidVoterIdError, InvalidVoterNameError

VOTER_ID_LENGTH = 8


def validate_voter_id(raw_voter_id: str) -> str:
    """Check that a voter ID is exactly 8 digits.

    :param raw_voter_id: The voter ID as typed by the user.
    :return: The voter ID with spaces removed from both ends.
    :raises InvalidVoterIdError: If the ID is blank, has non-digits, or is the wrong length.
    """
    voter_id = raw_voter_id.strip()

    if voter_id == "":
        raise InvalidVoterIdError("Voter ID is required.")
    if not voter_id.isdigit():
        raise InvalidVoterIdError("Voter ID must contain digits only (0-9).")
    if len(voter_id) != VOTER_ID_LENGTH:
        raise InvalidVoterIdError(f"Voter ID must be exactly {VOTER_ID_LENGTH} digits "
                                  f"(you entered {len(voter_id)}).")

    return voter_id


def validate_voter_name(raw_voter_name: str) -> str:
    """Check that a voter's name is filled in and valid.

    :param raw_voter_name: The name as typed by the user.
    :return: The cleaned-up name.
    :raises InvalidVoterNameError: If the name is not valid.
    """
    voter_name = raw_voter_name.strip()

    if voter_name == "":
        raise InvalidVoterNameError("Full name is required.")

    # TODO (my part): add the rest of the name rules. Each one should raise
    # InvalidVoterNameError with a clear message:
    #   - the name must be 2 to 40 characters long
    #   - the name must start with a letter
    #   - only letters, spaces, hyphens (-), and apostrophes (') are allowed
    return voter_name
