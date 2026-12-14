import sys
from pathlib import Path

# Tests import the backend modules directly (priority, planner, quiz, validators)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
