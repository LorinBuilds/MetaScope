# MetaScope

**Explore the hidden metadata inside your files.**

MetaScope is a Windows desktop application for viewing, analyzing, and managing metadata across different file formats. It provides a simple graphical interface to inspect file information without requiring command-line tools.

## Screenshots

### Main Window

![MetaScope Main Window](assets/screenshots/Main%20Window.png)

### Excel Metadata

![MetaScope Excel Metadata](assets/screenshots/Excel%20Metadata.png)

## Features

- View and inspect metadata from multiple file formats.
- Simple and user-friendly graphical interface.
- Support for image, document, audio, and video files.
- Export metadata to Excel.
- Save a copy of files when needed.
- Delete metadata where supported by the file format.
- Windows installer for easy installation.

## Supported File Formats

| Category | Supported Formats |
|---|---|
| Images | JPG, JPEG, PNG, TIFF, WebP, HEIC, HEIF |
| Documents | PDF, DOCX, DOCM, XLSX, XLSM, PPTX, PPTM |
| Audio | MP3, FLAC, M4A, OGG, WAV |
| Video | MP4, MOV, MKV, AVI, WEBM, WMV, FLV, M4V |

*Metadata availability depends on the file format and the information stored in the file.*

## Download

Download the latest Windows release:

**[MetaScope 1.0.0 – GitHub Releases](https://github.com/LorinBuilds/MetaScope/releases/tag/v1.0.0)**

Download the installer from the Assets section of the release page and run it to install MetaScope.

## Installation from Source

### Requirements

- Windows
- Python 3.11 or later
- Dependencies listed in `requirements.txt`

### Setup

Clone the repository:

```bash
git clone https://github.com/LorinBuilds/MetaScope.git
cd MetaScope
```

Create a virtual environment and install dependencies:

```bash
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the application:

```bash
.venv\Scripts\python.exe main.py
```

## Building the Windows Executable

MetaScope uses PyInstaller to package the application.

Build the executable on Windows:

```bash
.venv\Scripts\python.exe build_exe.py
```

The executable will be generated in:

```text
dist\MetaScope.exe
```

The project also includes `MetaScope.spec` for PyInstaller configuration.

## Creating the Windows Installer

MetaScope uses Inno Setup to create its Windows installer.

1. Build `dist\MetaScope.exe` first.
2. Open `installer\MetaScope.iss` with Inno Setup Compiler.
3. Compile the installer.
4. The installer will be generated in the configured output directory.

The installer can provide:

- Windows installation wizard
- Start Menu shortcut
- Optional Desktop shortcut
- Uninstaller registration

## Optional FFmpeg Support

Some video metadata operations may require FFmpeg.

You can install FFmpeg separately and add it to your Windows PATH. Check the application and installer configuration for any additional FFmpeg requirements.

## Important Notes

- Metadata availability varies depending on the file format and source file.
- Saving a file as a copy does not necessarily modify the original file's metadata.
- Deleting metadata may modify the original file. Always keep a backup before performing metadata deletion.
- Test the executable and installer before distributing them.

## Project Structure

```text
MetaScope/
├── assets/
│   ├── icons/
│   └── screenshots/
├── installer/
├── scripts/
├── src/
│   ├── core/
│   ├── gui/
│   ├── handlers/
│   └── utils/
├── tests/
├── main.py
├── build_exe.py
├── MetaScope.spec
├── requirements.txt
├── README.md
└── README.fa.md
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

Developed by **[LorinBuilds](https://github.com/LorinBuilds)**.