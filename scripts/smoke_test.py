"""Quick smoke test to verify the handler registry works."""
import sys
from pathlib import Path

# Make the project root importable regardless of the current working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.dispatcher import Dispatcher  # noqa: E402


def main() -> None:
    dispatcher = Dispatcher()
    print("Supported extensions:", dispatcher.supported_extensions())
    print("Registered handlers:")
    for entry in dispatcher.list_handlers():
        print(f"  - {entry['name']}: {entry['extensions']}")


if __name__ == "__main__":
    main()