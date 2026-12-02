"""Starts the Vote Tally app. Run it with: python main.py"""
# AI-assisted: initial draft generated with Claude (Anthropic AI assistant).

import os
import sys

from PyQt6.QtWidgets import QApplication

from vote_controller import VoteController

VOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "votes.csv")


def main() -> None:
    """Create the app, show the voting window, and run until it is closed."""
    application = QApplication(sys.argv)
    application.setStyle("Fusion")
    window = VoteController(VOTES_FILE)
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    main()
