"""Entry point for the Vote Tally application (Lab 1 upgraded to a PyQt6 GUI).

Run this file to start the app:  python main.py
"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from vote_controller import VoteController

# votes.csv is kept next to this file, so it is found no matter which folder
# the app is started from.
VOTES_FILE_PATH: Path = Path(__file__).resolve().parent / "votes.csv"


def main() -> None:
    """Create the Qt application, show the voting window, and start the event loop."""
    application = QApplication(sys.argv)
    application.setStyle("Fusion")  # Same look on Windows, macOS, and Linux.
    window = VoteController(VOTES_FILE_PATH)
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
