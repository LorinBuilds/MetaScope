"""Utilities for exporting metadata to Excel."""
from pathlib import Path

from openpyxl import Workbook


def export_to_excel(
    metadata: dict,
    output_path: str | Path,
    source_file: str | Path | None = None,
) -> None:
    """Write a metadata dictionary to an Excel worksheet."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Metadata"

    # Column widths
    sheet.column_dimensions["A"].width = 40
    sheet.column_dimensions["B"].width = 80

    # Header
    sheet.append(["Key", "Value"])

    if source_file:
        sheet.append(["Source File", str(source_file)])

    for key, value in metadata.items():
        sheet.append([str(key), str(value)])

    workbook.save(str(output_path))