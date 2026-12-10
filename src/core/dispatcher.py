"""
Picks the appropriate handler based on the file extension.
"""
from pathlib import Path

from src.handlers.base_handler import BaseHandler
from src.handlers.image_handler import ImageHandler
from src.handlers.pdf_handler import PDFHandler
from src.handlers.audio_handler import AudioHandler
from src.handlers.office_handler import OfficeHandler
from src.handlers.video_handler import VideoHandler  # <--- THIS WAS MISSING


class HandlerNotFoundError(Exception):
    """Raised when no handler matches the given file extension."""


class Dispatcher:
    """Manages handlers and selects the right one per file."""

    def __init__(self) -> None:
        self._handlers: list[BaseHandler] = []
        self._register_defaults()

    def _register_defaults(self) -> None:
        """Register all available handlers here."""
        self.register(ImageHandler())
        self.register(PDFHandler())
        self.register(AudioHandler())
        self.register(OfficeHandler())
        self.register(VideoHandler())  # <--- NOW IT IS DEFINED

    def register(self, handler: BaseHandler) -> None:
        """Add a new handler to the registry."""
        self._handlers.append(handler)

    def get_handler(self, path: str | Path) -> BaseHandler:
        """Return the appropriate handler for the given file."""
        for handler in self._handlers:
            if handler.supports(path):
                return handler
        raise HandlerNotFoundError(
            f"No handler registered for extension '{Path(path).suffix}'."
        )

    def supported_extensions(self) -> list[str]:
        """Return a list of all supported file extensions."""
        extensions: list[str] = []
        for handler in self._handlers:
            extensions.extend(handler.supported_extensions)
        return sorted(set(extensions))

    def list_handlers(self) -> list[dict]:
        """Return a summary of all registered handlers (used by GUI/smoke_test)."""
        return [
            {
                "name": handler.display_name,
                "extensions": list(handler.supported_extensions),
            }
            for handler in self._handlers
        ]