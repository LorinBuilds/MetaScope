"""Handler for audio files (MP3, FLAC, etc.) with security analysis."""
from pathlib import Path
from typing import Any
import hashlib
from mutagen import File as MutagenFile
from mutagen.id3 import ID3

from .base_handler import BaseHandler


class AudioHandler(BaseHandler):
    supported_extensions = (".mp3", ".flac", ".m4a", ".ogg", ".wav")
    display_name = "Audio (Forensics)"

    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        path = str(path)
        result: dict[str, Any] = {}

        # 1. File Info & Hash
        try:
            file_bytes = Path(path).read_bytes()
            result["File Info"] = {
                "Filename": Path(path).name,
                "Size (bytes)": len(file_bytes),
                "SHA-256": hashlib.sha256(file_bytes).hexdigest(),
            }
        except Exception as exc:
            result["File Info"] = {"Error": str(exc)}

        # 2. Audio Properties & Tags
        try:
            audio = MutagenFile(path)
            if audio is None:
                raise ValueError("Unsupported audio format")

            props = {}
            if audio.info:
                props["Duration (s)"] = round(getattr(audio.info, "length", 0), 2)
                props["Bitrate"] = getattr(audio.info, "bitrate", "Unknown")
                props["Sample Rate"] = getattr(audio.info, "sample_rate", "Unknown")
            result["Audio Properties"] = props

            tags = {}
            if audio.tags:
                for key, value in audio.tags.items():
                    if "APIC" in key or "PIC" in key:
                        continue
                    tags[str(key)] = str(value)
            
            if tags:
                result["Tags"] = tags
            else:
                result["Tags"] = {"Status": "No tags found."}

        except Exception as exc:
            result["Audio Info"] = {"Error": str(exc)}

        # 3. Security & Forensics
        security = {}
        try:
            if path.lower().endswith(".mp3"):
                with open(path, "rb") as f:
                    header = f.read(10)
                    if header.startswith(b"ID3"):
                        security["ID3v2"] = "Present"
                    
                    f.seek(-128, 2)
                    if f.read(3) == b"TAG":
                        security["ID3v1"] = "Present (Possible duplicate hidden tags)"
            
            if self._has_trailing_data(path):
                security["Trailing Data"] = "Yes (Hidden payload possible)"

        except Exception:
            pass

        if security:
            result["Security & Forensics"] = security

        return result

    def remove_metadata(self, path: str | Path) -> bool:
        path = str(path)
        try:
            if path.lower().endswith(".mp3"):
                # 1. Remove ID3v2 (Beginning of file)
                try:
                    tags = ID3(path)
                    tags.delete()
                    tags.save()
                except Exception:
                    pass # No ID3v2 found
                
                # 2. Remove ID3v1 (Last 128 bytes)
                with open(path, "r+b") as f:
                    f.seek(0, 2) # Go to end
                    if f.tell() >= 128:
                        f.seek(-128, 2)
                        if f.read(3) == b"TAG":
                            f.seek(-128, 2)
                            f.truncate() # Chop off the 128-byte ID3v1 tag
                return True
            else:
                # For FLAC, M4A, etc.
                audio = MutagenFile(path)
                if audio is not None:
                    if audio.tags is not None:
                        audio.tags.clear()
                        audio.save()
                    return True
                return False
        except Exception as e:
            print(f"Audio strip error: {e}")
            return False

    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        path = str(path)
        try:
            audio = MutagenFile(path)
            if audio is None:
                return False
            
            if audio.tags is None:
                if path.lower().endswith(".mp3"):
                    audio.add_tags()
                else:
                    return False

            for key, value in new_meta.items():
                if key in ["Duration (s)", "Bitrate", "Sample Rate", "ID3v2", "ID3v1", "Trailing Data", "Status"]:
                    continue
                audio.tags[key] = str(value)
            
            audio.save()
            return True
        except Exception as e:
            print(f"Audio edit error: {e}")
            return False

    def _has_trailing_data(self, path: str) -> bool:
        try:
            with open(path, "rb") as f:
                f.seek(-256, 2)
                end_data = f.read()
                return b"\x00" * 10 in end_data
        except Exception:
            return False