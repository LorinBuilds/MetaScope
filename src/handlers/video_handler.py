"""Handler for video files with technical and GPS metadata extraction."""
from pathlib import Path
from typing import Any
import hashlib
import os
import sys
import tempfile
import exifread
from pymediainfo import MediaInfo

from .base_handler import BaseHandler


class VideoHandler(BaseHandler):
    supported_extensions = (".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv", ".flv", ".m4v")
    display_name = "Video (Forensics)"

    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        path_str = str(path)
        result: dict[str, Any] = {}

        # 1. File Info & Hash
        try:
            file_bytes = Path(path_str).read_bytes()
            result["File Info"] = {
                "Filename": Path(path_str).name,
                "Size (bytes)": len(file_bytes),
                "SHA-256": hashlib.sha256(file_bytes).hexdigest(),
            }
        except Exception as exc:
            result["File Info"] = {"Error": str(exc)}

        # 2. Technical Video Properties (via pymediainfo)
        try:
            media_info = MediaInfo.parse(path_str)
            for track in media_info.tracks:
                if track.track_type == "Video":
                    result["Video Properties"] = {
                        "Format": getattr(track, "format", "Unknown"),
                        "Codec": getattr(track, "codec", "Unknown"),
                        "Duration (s)": round(float(track.duration) / 1000, 2) if track.duration else "Unknown",
                        "Resolution": f"{track.width}x{track.height}" if track.width and track.height else "Unknown",
                        "Frame Rate": getattr(track, "frame_rate", "Unknown"),
                        "Bit Rate": getattr(track, "bit_rate", "Unknown"),
                    }
                elif track.track_type == "Audio":
                    result.setdefault("Audio Properties", {
                        "Format": getattr(track, "format", "Unknown"),
                        "Codec": getattr(track, "codec", "Unknown"),
                        "Channels": getattr(track, "channel_s", "Unknown"),
                        "Sample Rate": getattr(track, "sampling_rate", "Unknown"),
                    })
        except Exception as exc:
            result["Video Properties"] = {"Error": str(exc)}

        # 3. GPS Location (via exifread on QuickTime metadata)
        try:
            with open(path_str, "rb") as f:
                tags = exifread.process_file(f, details=False)
            
            lat_val = tags.get("GPS GPSLatitude")
            lat_ref = tags.get("GPS GPSLatitudeRef")
            lon_val = tags.get("GPS GPSLongitude")
            lon_ref = tags.get("GPS GPSLongitudeRef")

            if lat_val and lat_ref and lon_val and lon_ref:
                lat_dec = self._convert_gps(lat_val.values, str(lat_ref))
                lon_dec = self._convert_gps(lon_val.values, str(lon_ref))
                if lat_dec is not None and lon_dec is not None:
                    result["Location (GPS)"] = {
                        "Decimal Coordinates": f"{lat_dec}, {lon_dec}",
                        "Google Maps Link": f"https://www.google.com/maps?q={lat_dec},{lon_dec}",
                    }
        except Exception:
            pass

        # 4. Basic Security Check: trailing data after container end
        try:
            with open(path_str, "rb") as f:
                f.seek(-256, 2)
                end_data = f.read()
                if b"\x00" * 10 in end_data:
                    result["Security & Forensics"] = {
                        "Trailing Data": "Yes (Hidden payload possible)"
                    }
        except Exception:
            pass

        return result

    def remove_metadata(self, path: str | Path) -> bool:
        """
        Removes metadata. For MP4/M4V, uses mutagen (no ffmpeg needed).
        For other formats, falls back to ffmpeg.
        """
        path_str = str(path)
        
        # --- 1. Try mutagen for MP4/M4V (No ffmpeg required) ---
        if path_str.lower().endswith((".mp4", ".m4v")):
            try:
                from mutagen.mp4 import MP4
                video = MP4(path_str)
                if video.tags is not None:
                    video.delete()  # Removes all metadata tags
                    video.save()
                return True
            except Exception as e:
                print(f"Mutagen MP4 strip error: {e}")
                # If mutagen fails, fall through to ffmpeg

        # --- 2. Fallback to ffmpeg for other formats (MKV, AVI, etc.) ---
        import subprocess
        import shutil

        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            candidates = []
            if getattr(sys, "frozen", False):
                candidates.extend([
                    Path(sys.executable).resolve().parent / "ffmpeg.exe",
                    Path(getattr(sys, "_MEIPASS", "")) / "ffmpeg.exe",
                ])
            candidates.extend([
                Path(__file__).resolve().parents[2] / "tools" / "ffmpeg.exe",
                Path(__file__).resolve().parents[2] / "tools" / "ffmpeg",
            ])
            ffmpeg = next((str(item) for item in candidates if item.is_file()), None)

        if not ffmpeg:
            print("FFmpeg was not found. Install it or place ffmpeg.exe in the app folder.")
            return False

        # Keep the original extension because FFmpeg infers the container from it.
        fd, temp_path = tempfile.mkstemp(
            prefix=f".{Path(path_str).stem}_metascope_",
            suffix=Path(path_str).suffix,
            dir=str(Path(path_str).resolve().parent),
        )
        os.close(fd)
        try:
            subprocess.run(
                [ffmpeg, "-y", "-i", path_str, "-map_metadata", "-1", "-c", "copy", temp_path],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
            os.replace(temp_path, path_str)
            return True
        except Exception as e:
            print(f"FFmpeg strip error: {e}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False

    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        """
        Editing video metadata in-place is complex and depends heavily on the container.
        Not supported in this version.
        """
        print("Video metadata editing is currently not supported.")
        return False

    # ---------- Helpers ----------
    def _convert_gps(self, coords, ref: str) -> float | None:
        """Converts EXIF GPS coordinates (DMS) to Decimal Degrees."""
        try:
            d = float(coords[0].num) / float(coords[0].den)
            m = float(coords[1].num) / float(coords[1].den)
            s = float(coords[2].num) / float(coords[2].den)
            decimal = d + (m / 60.0) + (s / 3600.0)
            if ref in ['S', 'W']:
                decimal = -decimal
            return round(decimal, 6)
        except Exception:
            return None