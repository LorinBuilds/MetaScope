# MetaScope

MetaScope is a Windows desktop application for reading, editing, removing, and exporting file metadata.

## Supported Formats

- **Images:** JPG, JPEG, TIFF, WebP, PNG, HEIC, HEIF
- **Documents:** PDF, DOCX, DOCM, XLSX, XLSM, PPTX, PPTM
- **Audio:** MP3, FLAC, M4A, OGG, WAV
- **Video:** MP4, MOV, MKV, AVI, WEBM, WMV, FLV, M4V

## Download

The prebuilt Windows executable is available from the project's GitHub Releases page.

- **[Download the latest Windows version](https://github.com/OWNER/REPOSITORY/releases/latest)**

The executable is published as a Release asset and is not stored in the repository's root directory.

For users who prefer to build the application themselves, follow the instructions below.

## Build a Windows EXE

Build the executable on Windows. PyInstaller does not cross-compile Windows applications.

1. Install 64-bit Python 3.11 or 3.12.
2. Open the project folder in File Explorer.
3. Double-click `build_windows.bat`, or run these commands from the project directory:

   ```bat
   py -3 -m venv .venv
   .venv\Scripts\python.exe -m pip install --upgrade pip
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   .venv\Scripts\python.exe build_exe.py
   ```

4. The single-file executable will be created at:

   ```text
   dist\MetaScope.exe
   ```

The build script resolves paths relative to its own location, so it can be launched from any working directory. It also preserves the maintained `MetaScope.spec` file.

## Create the Windows Installer

MetaScope uses Inno Setup 7.1.1 (64-bit) to create its Windows installer.

1. Build `dist\MetaScope.exe` first.
2. Open `installer\MetaScope.iss` with Inno Setup Compiler.
3. Press **Compile**.
4. The installer will be created at:

   ```text
   release\MetaScope-Setup-1.0.0-x64.exe
   ```

The installer provides:

- A Windows installation wizard
- Start Menu shortcut
- Optional Desktop shortcut
- Uninstaller registration

## Optional FFmpeg Support

Video metadata removal for formats that require FFmpeg depends on `ffmpeg.exe`.

You can provide FFmpeg in either of these ways:

- Place `ffmpeg.exe` in the project's `tools` folder before building the installer. The Inno Setup script includes it when present.
- Install FFmpeg separately and add it to your Windows PATH.

The application also checks for `ffmpeg.exe` beside the installed application.

Only obtain FFmpeg from its official project distribution sources.

## Important Notes

- **Save As** creates a copy of the file; it does not, by itself, edit metadata.
- Metadata removal can permanently modify files. Keep backups of important originals.
- Test the executable and installer on a clean Windows machine before distributing them.
- Download prebuilt versions only from the project's official GitHub Releases page.

## License

See the repository's `LICENSE` file for licensing information.