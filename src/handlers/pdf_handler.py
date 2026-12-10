"""Handler for PDF files with security-oriented metadata extraction."""
from pathlib import Path
from typing import Any
import pymupdf  # PyMuPDF is imported as 'pymupdf' in newer versions
import tempfile
import os

from .base_handler import BaseHandler


class PDFHandler(BaseHandler):
    supported_extensions = (".pdf",)
    display_name = "PDF (Forensics)"

    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        path = str(path)
        result: dict[str, Any] = {}

        try:
            doc = pymupdf.open(path)
            meta = doc.metadata

            # 1. Basic Document Info
            result["Document Info"] = {
                "Pages": doc.page_count,
                "Is Encrypted": "Yes" if doc.is_encrypted else "No",
                "Is Repaired": "Yes (Suspicious)" if doc.is_repaired else "No",
                "Embedded Files": doc.embfile_count(),
            }

            # 2. Standard Metadata (Author, Creator, Producer, Dates)
            if meta:
                cleaned_meta = {k: str(v) for k, v in meta.items() if v and str(v).strip()}
                if cleaned_meta:
                    result["Metadata"] = cleaned_meta
                else:
                    result["Metadata"] = {"Status": "No standard metadata found."}

            # 3. Security & Forensics Checks
            security_findings = {}
            
            # Check for JavaScript (often used in malicious PDFs)
            js_found = False
            for page in doc:
                if page.get_links():
                    for link in page.get_links():
                        if "javascript" in str(link).lower():
                            js_found = True
                            break
            if js_found:
                security_findings["JavaScript"] = "Potentially present (High Risk)"

            # Check for embedded files (malware payloads)
            if doc.embfile_count() > 0:
                security_findings["Embedded Files"] = f"{doc.embfile_count()} file(s) attached"
                # Could list file names here if needed: doc.embfile_names()

            if security_findings:
                result["Security & Forensics"] = security_findings

            doc.close()
        except Exception as exc:
            result["Error"] = str(exc)

        return result

    def remove_metadata(self, path: str | Path) -> bool:
        path = str(path)
        fd, temp_path = tempfile.mkstemp(prefix=".metascope_", suffix=".pdf", dir=str(Path(path).resolve().parent))
        os.close(fd)
        try:
            doc = pymupdf.open(path)
            # Clear all standard metadata
            doc.set_metadata({})
            
            # Save with garbage collection to physically remove hidden data
            doc.save(temp_path, garbage=4, deflate=True)
            doc.close()
            
            # Replace original file
            Path(temp_path).replace(path)
            return True
        except Exception:
            if Path(temp_path).exists():
                Path(temp_path).unlink()
            return False

    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        path = str(path)
        fd, temp_path = tempfile.mkstemp(prefix=".metascope_", suffix=".pdf", dir=str(Path(path).resolve().parent))
        os.close(fd)
        try:
            doc = pymupdf.open(path)
            current_meta = doc.metadata or {}
            
            for key, value in new_meta.items():
                if key in ["author", "title", "subject", "keywords", "creator", "producer"]:
                    current_meta[key] = str(value)
                elif key in ["creationDate", "modDate"]:
                    # Dates must be in PDF format: D:YYYYMMDDHHmmSS
                    current_meta[key] = str(value)
            
            doc.set_metadata(current_meta)
            doc.save(temp_path, garbage=4, deflate=True)
            doc.close()
            
            Path(temp_path).replace(path)
            return True
        except Exception as exc:
            print(exc) # For debugging
            if Path(temp_path).exists():
                Path(temp_path).unlink()
            return False