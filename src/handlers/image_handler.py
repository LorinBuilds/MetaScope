"""Handler for image files with comprehensive security and forensic metadata extraction."""
from pathlib import Path
from typing import Any
import hashlib
import datetime
import os
import piexif
import exifread
from PIL import Image
import jdatetime
from pillow_heif import register_heif_opener

from .base_handler import BaseHandler


class ImageHandler(BaseHandler):
    supported_extensions = (".jpg", ".jpeg", ".tiff", ".tif", ".webp", ".png", ".heic", ".heif")
    display_name = "Image (Forensics)"

    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        path = str(path)
        result: dict[str, Any] = {}

        register_heif_opener()

        try:
            file_bytes = Path(path).read_bytes()
            result["File Info"] = {
                "Filename": Path(path).name,
                "Size (bytes)": len(file_bytes),
                "SHA-256": hashlib.sha256(file_bytes).hexdigest(),
            }
        except Exception as exc:
            result["File Info"] = {"Error": str(exc)}

        has_exif = False
        try:
            with Image.open(path) as img:
                result["File Info"]["Format"] = img.format
                result["File Info"]["Dimensions"] = f"{img.width}x{img.height}"
                result["File Info"]["Mode"] = img.mode
                
                if img.info.get("icc_profile"):
                    result["File Info"]["ICC Profile"] = "Present"
                
                result["Security & Forensics"] = self._analyze_lsb(img)
        except Exception as exc:
            result["File Info"]["Image Error"] = str(exc)

        try:
            with open(path, "rb") as f:
                tags = exifread.process_file(f, details=False)
            
            if tags:
                has_exif = True
                result["Camera & Device"] = {}
                result["Timestamps"] = {}
                gps_data = {}
                result["Software & Editing"] = {}
                result["Other EXIF"] = {}

                lat_val = tags.get("GPS GPSLatitude")
                lat_ref = tags.get("GPS GPSLatitudeRef")
                lon_val = tags.get("GPS GPSLongitude")
                lon_ref = tags.get("GPS GPSLongitudeRef")

                if lat_val and lat_ref and lon_val and lon_ref:
                    lat_dec = self._convert_gps(lat_val.values, str(lat_ref))
                    lon_dec = self._convert_gps(lon_val.values, str(lon_ref))
                    if lat_dec is not None and lon_dec is not None:
                        gps_data["Decimal Coordinates"] = f"{lat_dec}, {lon_dec}"
                        gps_data["Google Maps Link"] = f"https://www.google.com/maps?q={lat_dec},{lon_dec}"

                for tag, value in tags.items():
                    if "Thumbnail" in tag or "GPS" in tag:
                        continue
                    str_val = str(value)
                    if tag.startswith("Image Make") or tag.startswith("Image Model") or "Lens" in tag:
                        result["Camera & Device"][tag] = str_val
                    elif "Date" in tag:
                        result["Timestamps"][tag] = str_val
                        shamsi_date = self._convert_to_shamsi(str_val)
                        if shamsi_date:
                            result["Timestamps"][f"{tag} (Shamsi)"] = shamsi_date
                    elif "Software" in tag:
                        result["Software & Editing"][tag] = str_val
                    else:
                        result["Other EXIF"][tag] = str_val

                if gps_data:
                    result["Location (GPS)"] = gps_data
        except Exception as exc:
            result["Other EXIF"] = {"Error": str(exc)}

        if not has_exif and path.lower().endswith((".heic", ".heif")):
            try:
                with Image.open(path) as img:
                    exif_data = img.getexif()
                    if exif_data:
                        has_exif = True
                        result["Camera & Device"] = {}
                        result["Timestamps"] = {}
                        result["Software & Editing"] = {}
                        result["Other EXIF"] = {}
                        for tag_id, value in exif_data.items():
                            tag_name = Image.ExifTags.TAGS.get(tag_id, f"Tag_{tag_id}")
                            str_val = str(value)
                            if "Make" in tag_name or "Model" in tag_name:
                                result["Camera & Device"][tag_name] = str_val
                            elif "Date" in tag_name:
                                result["Timestamps"][tag_name] = str_val
                            elif "Software" in tag_name:
                                result["Software & Editing"][tag_name] = str_val
                            else:
                                result["Other EXIF"][tag_name] = str_val
            except Exception:
                pass

        if not has_exif:
            result["EXIF Analysis"] = {
                "Status": "No EXIF data found. The file may have been stripped by social media or privacy tools."
            }

        return {k: v for k, v in result.items() if v}

    def _convert_gps(self, coords, ref: str) -> float | None:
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

    def _convert_to_shamsi(self, date_str: str) -> str | None:
        try:
            dt = datetime.datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
            shamsi = jdatetime.datetime.fromgregorian(datetime=dt)
            return shamsi.strftime("%Y/%m/%d %H:%M:%S")
        except Exception:
            return None

    def _analyze_lsb(self, img: Image.Image) -> dict[str, str]:
        analysis = {}
        try:
            if img.mode != "RGB":
                img = img.convert("RGB")
            pixels = list(img.getdata())[:1000]
            lsb_ones = sum((r & 1) + (g & 1) + (b & 1) for r, g, b in pixels)
            ratio = lsb_ones / (len(pixels) * 3)
            analysis["LSB Entropy"] = f"Normal ({ratio:.2f})" if 0.45 <= ratio <= 0.55 else f"Suspicious! ({ratio:.2f})"
            if self._has_trailing_data(str(img.filename)):
                analysis["Trailing Data"] = "Yes (Hidden payload possible)"
        except Exception as e:
            analysis["LSB Error"] = str(e)
        return analysis

    def _has_trailing_data(self, path: str) -> bool:
        try:
            with open(path, "rb") as f:
                data = f.read()
            if path.lower().endswith((".jpg", ".jpeg")):
                return not data.rstrip().endswith(b'\xff\xd9')
            if path.lower().endswith(".png"):
                return b'IEND' not in data[-20:]
        except Exception:
            return False
        return False

    def remove_metadata(self, path: str | Path) -> bool:
        path = str(path)
        temp_path = path + ".tmp"

        try:
            if os.path.exists(path):
                os.chmod(path, 0o777) # Ensure writable
                
            register_heif_opener()
            with Image.open(path) as img:
                # The Nuclear Option: Recreate the image pixel by pixel.
                # This drops ALL metadata (EXIF, XMP, ICC, etc.)
                data = list(img.getdata())
                clean_img = Image.new(img.mode, img.size)
                clean_img.putdata(data)
                
                # Save without any EXIF
                clean_img.save(temp_path, format=img.format)
            
            os.replace(temp_path, path)
            return True

        except Exception as e:
            print(f"Error stripping metadata: {e}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False

    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        path = str(path)
        temp_path = path + ".tmp"
        
        if os.path.exists(path):
            os.chmod(path, 0o777)

        if path.lower().endswith((".heic", ".heif")):
            try:
                register_heif_opener()
                with Image.open(path) as img:
                    exif = img.getexif()
                    for key, value in new_meta.items():
                        # e.g., "Image Make" -> "Make"
                        clean_key = key.replace("Image ", "").replace("EXIF ", "").strip()
                        tag_id = None
                        for tid, tag_name in Image.ExifTags.TAGS.items():
                            if tag_name.lower() == clean_key.lower():
                                tag_id = tid
                                break
                        if tag_id:
                            exif[tag_id] = value
                    img.save(temp_path, format=img.format, exif=exif)
                os.replace(temp_path, path)
                return True
            except Exception as e:
                print(f"HEIC edit error: {e}")
                if os.path.exists(temp_path): os.remove(temp_path)
                return False

        try:
            try:
                exif_dict = piexif.load(path)
            except Exception:
                exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "Interop": {}}

            for key, value in new_meta.items():
                if key.startswith("EXIF "):
                    ifd_name, tag_name = "Exif", key.replace("EXIF ", "").strip()
                elif key.startswith("Image "):
                    ifd_name, tag_name = "0th", key.replace("Image ", "").strip()
                elif key.startswith("GPS "):
                    ifd_name, tag_name = "GPS", key.replace("GPS ", "").strip()
                elif "." in key:
                    ifd_name, tag_name = key.split(".", 1)
                else:
                    ifd_name, tag_name = "0th", key.strip()

                if ifd_name not in exif_dict:
                    continue

                tag_id = None
                for tid, info in piexif.TAGS.get(ifd_name, {}).items():
                    if info.get("name").lower() == tag_name.lower():
                        tag_id = tid
                        break

                if tag_id is not None:
                    if isinstance(value, str):
                        value = value.encode("utf-8")
                    exif_dict[ifd_name][tag_id] = value

            piexif.insert(piexif.dump(exif_dict), path)
            return True
        except Exception as e:
            print(f"Edit error: {e}")
            return False