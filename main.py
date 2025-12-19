import sys
from pathlib import Path

# Add src to sys.path so we can import the package
ROOT = Path(__file__).parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from award_ceremony.main import main  # noqa: E402

if __name__ == "__main__":
    main()
