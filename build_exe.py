
"""
MetaScope Windows EXE + Installer Builder
Requires:
    - Windows 10/11 x64
    - Python x64
    - PyInstaller
    - Inno Setup 7.x

Usage:
    py -3 build_exe.py
    py -3 build_exe.py --skip-installer
    py -3 build_exe.py --installer-only
    py -3 build_exe.py --no-clean
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SPEC = ROOT / "MetaScope.spec"
ISS = ROOT / "installer" / "MetaScope.iss"

DIST = ROOT / "dist"
BUILD = ROOT / "build"
RELEASE = ROOT / "release"

EXE = DIST / "MetaScope.exe"

DEFAULT_VERSION = "1.0.0"


def run(command):
    command = [str(x) for x in command]

    print("\n+", subprocess.list2cmdline(command))

    subprocess.run(
        command,
        cwd=ROOT,
        check=True
    )


def find_inno_setup():

    found = shutil.which("ISCC.exe")

    if found:
        return Path(found)

    locations = []

    for env in (
        "ProgramFiles",
        "ProgramFiles(x86)",
        "LOCALAPPDATA"
    ):

        base = os.environ.get(env)

        if not base:
            continue

        base = Path(base)

        locations.extend([
            base / "Inno Setup 7" / "ISCC.exe",
            base / "Programs" / "Inno Setup 7" / "ISCC.exe"
        ])

    for path in locations:

        if path.is_file():
            print("Inno Setup found:", path)
            return path

    return None


def check_project():

    required = [
        ROOT / "main.py",
        SPEC,
        ISS,
        ROOT / "requirements.txt",
        ROOT / "assets" / "icons" / "MetaScope_App_Icon_1024.ico"
    ]

    missing = [
        path for path in required
        if not path.is_file()
    ]

    if missing:

        for path in missing:
            print("MISSING:", path)

        raise FileNotFoundError(
            "Some required project files are missing."
        )


def install_dependencies():

    requirements = ROOT / "requirements.txt"

    print("\nInstalling project dependencies...")

    run([
        sys.executable,
        "-m",
        "pip",
        "install",
        "-r",
        str(requirements)
    ])

    run([
        sys.executable,
        "-m",
        "pip",
        "install",
        "--upgrade",
        "pyinstaller"
    ])


def build_exe(clean=True):

    print("\n" + "=" * 55)
    print("BUILDING METASCOPE EXE")
    print("=" * 55)

    if clean:

        for folder in (BUILD, DIST):

            if folder.exists():

                print("Cleaning:", folder)

                shutil.rmtree(folder)

    run([
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        str(SPEC)
    ])

    if not EXE.is_file():

        raise FileNotFoundError(
            "MetaScope.exe was not generated."
        )

    print("\nEXE BUILD SUCCESSFUL")
    print(EXE)


def build_installer(version):

    print("\n" + "=" * 55)
    print("BUILDING METASCOPE INSTALLER")
    print("=" * 55)

    if not EXE.is_file():

        raise FileNotFoundError(
            "MetaScope.exe not found. Build EXE first."
        )

    compiler = find_inno_setup()

    if not compiler:

        raise FileNotFoundError(
            "Inno Setup 7 ISCC.exe not found. "
            "Install Inno Setup 7.1.1 first."
        )

    RELEASE.mkdir(
        parents=True,
        exist_ok=True
    )

    output = RELEASE / (
        f"MetaScope-Setup-{version}-x64.exe"
    )

    if output.exists():
        output.unlink()

    run([
        compiler,
        f"/DAppVersion={version}",
        ISS
    ])

    if not output.is_file():

        raise FileNotFoundError(
            f"Installer was not created: {output}"
        )

    print("\nINSTALLER BUILD SUCCESSFUL")
    print(output)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--skip-installer",
        action="store_true"
    )

    parser.add_argument(
        "--installer-only",
        action="store_true"
    )

    parser.add_argument(
        "--no-install-deps",
        action="store_true"
    )

    parser.add_argument(
        "--no-clean",
        action="store_true"
    )

    parser.add_argument(
        "--version",
        default=DEFAULT_VERSION
    )

    args = parser.parse_args()

    if args.installer_only and args.skip_installer:
        parser.error(
            "--installer-only cannot be combined with --skip-installer"
        )

    if not re.fullmatch(r"\d+(\.\d+){1,3}", args.version):
        parser.error("Invalid version format.")

    if os.name != "nt":

        print("ERROR: Windows is required.")
        return 2

    if sys.maxsize <= 2**32:

        print("ERROR: 64-bit Python is required.")
        return 2

    try:

        check_project()

        if not args.installer_only:

            if not args.no_install_deps:
                install_dependencies()

            build_exe(
                clean=not args.no_clean
            )

        if not args.skip_installer:

            build_installer(args.version)

        print("\n" + "=" * 55)
        print("METASCOPE BUILD COMPLETED")
        print("=" * 55)

        return 0

    except subprocess.CalledProcessError as error:

        print("\nBUILD FAILED")
        print("Exit code:", error.returncode)

        return error.returncode or 1

    except (FileNotFoundError, OSError) as error:

        print("\nBUILD ERROR:")
        print(error)

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
