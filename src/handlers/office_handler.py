"""Handler for Office files (Word, Excel, PowerPoint) with forensic extraction."""
from pathlib import Path
from typing import Any
import hashlib

import docx
import openpyxl
import pptx

from .base_handler import BaseHandler


class OfficeHandler(BaseHandler):
    supported_extensions = (".docx", ".docm", ".xlsx", ".xlsm", ".pptx", ".pptm")
    display_name = "Office (Forensics)"

    def read_metadata(self, path: str | Path) -> dict[str, Any]:
        path_str = str(path)
        ext = Path(path_str).suffix.lower()
        result: dict[str, Any] = {}

        # 1. File Info & Hash
        try:
            file_bytes = Path(path_str).read_bytes()
            result["File Info"] = {
                "Filename": Path(path_str).name,
                "Size (bytes)": len(file_bytes),
                "SHA-256": hashlib.sha256(file_bytes).hexdigest(),
            }
            
            # Check for macros (very important for security)
            if ext in (".docm", ".xlsm", ".pptm"):
                result["Security & Forensics"] = {
                    "Macros": "Yes (High Risk: Macro-enabled file format)"
                }
                
        except Exception as exc:
            result["File Info"] = {"Error": str(exc)}

        # 2. Extract Properties based on file type
        try:
            props = None
            if ext in (".docx", ".docm"):
                doc = docx.Document(path_str)
                props = doc.core_properties
                result["Document Info"] = {"Type": "Word Document", "Paragraphs": len(doc.paragraphs)}
            elif ext in (".xlsx", ".xlsm"):
                wb = openpyxl.load_workbook(path_str, read_only=True, data_only=True)
                props = wb.properties
                result["Document Info"] = {"Type": "Excel Spreadsheet", "Sheets": len(wb.sheetnames)}
            elif ext in (".pptx", ".pptm"):
                prs = pptx.Presentation(path_str)
                props = prs.core_properties
                result["Document Info"] = {"Type": "PowerPoint Presentation", "Slides": len(prs.slides)}

            if props:
                meta_dict = {}
                # List of standard core properties to extract
                prop_names = [
                    "author", "category", "comments", "content_status", 
                    "created", "identifier", "keywords", "language", 
                    "last_modified_by", "last_printed", "modified", 
                    "revision", "subject", "title", "version"
                ]
                
                for prop_name in prop_names:
                    if hasattr(props, prop_name):
                        val = getattr(props, prop_name)
                        if val: # Only add if not empty
                            meta_dict[prop_name] = str(val)
                
                if meta_dict:
                    result["Metadata"] = meta_dict
                else:
                    result["Metadata"] = {"Status": "No metadata found."}

        except Exception as exc:
            result["Error"] = f"Failed to parse office document: {exc}"

        return result

    def remove_metadata(self, path: str | Path) -> bool:
        path_str = str(path)
        ext = Path(path_str).suffix.lower()
        try:
            if ext in (".docx", ".docm"):
                doc = docx.Document(path_str)
                props = doc.core_properties
                self._clear_props(props)
                doc.save(path_str)
            elif ext in (".xlsx", ".xlsm"):
                wb = openpyxl.load_workbook(path_str)
                props = wb.properties
                self._clear_props(props)
                wb.save(path_str)
            elif ext in (".pptx", ".pptm"):
                prs = pptx.Presentation(path_str)
                props = prs.core_properties
                self._clear_props(props)
                prs.save(path_str)
            return True
        except Exception:
            return False

    def edit_metadata(self, path: str | Path, new_meta: dict[str, Any]) -> bool:
        path_str = str(path)
        ext = Path(path_str).suffix.lower()
        try:
            if ext in (".docx", ".docm"):
                doc = docx.Document(path_str)
                for k, v in new_meta.items():
                    if hasattr(doc.core_properties, k): setattr(doc.core_properties, k, str(v))
                doc.save(path_str)
            elif ext in (".xlsx", ".xlsm"):
                wb = openpyxl.load_workbook(path_str)
                for k, v in new_meta.items():
                    if hasattr(wb.properties, k): setattr(wb.properties, k, str(v))
                wb.save(path_str)
            elif ext in (".pptx", ".pptm"):
                prs = pptx.Presentation(path_str)
                for k, v in new_meta.items():
                    if hasattr(prs.core_properties, k): setattr(prs.core_properties, k, str(v))
                prs.save(path_str)
            return True
        except Exception:
            return False
    def _clear_props(self, props: Any) -> None:
        """Helper to wipe all core properties."""
        prop_names = [
            "author", "category", "comments", "content_status", 
            "created", "identifier", "keywords", "language", 
            "last_modified_by", "last_printed", "modified", 
            "revision", "subject", "title", "version"
        ]
        for prop_name in prop_names:
            if hasattr(props, prop_name):
                try:
                    setattr(props, prop_name, None)
                except Exception:
                    pass