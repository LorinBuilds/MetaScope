"""
Abstract base class for all metadata handlers.

Every handler is responsible for one (or more) file format(s)
and implements three standard operations: read, remove, edit.
"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class BaseHandler(ABC):
    """Abstract base class for metadata handlers."""

    #: File extensions supported by this handler (lowercase, with dot).
    supported_extensions: tuple[str, ...] = ()

    #: Human-readable name shown in the GUI.
    display_name: str = "Unknown"

    @abstractmethod
    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        """Read metadata from the file and return it as a key-value dict."""
        ...

    @abstractmethod
    def remove_metadata(self, path: str | Path) -> bool:
        """Remove all metadata from the file. Return True on success."""
        ...

    @abstractmethod
    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        """Write or update metadata fields. Return True on success."""
        ...

    def supports(self, path: str | Path) -> bool:
        """Return True if this handler can process the given file."""
        return Path(path).suffix.lower() in self.supported_extensions