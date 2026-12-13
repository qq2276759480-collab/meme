#!/usr/bin/env python3
import os
import sys
import subprocess
import shutil
from pathlib import Path

def download_ffmpeg():
    """Download and install FFmpeg"""
    print("\nDownloading FFmpeg...")
    print("This may take a few minutes...\n")

    url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
    zip_file = "ffmpeg.zip"

    try:
        # Try using curl first
        result = subprocess.run(
            ["curl", "-L", "-o", zip_file, url],
            capture_output=True,
            timeout=300
        )

        if result.returncode != 0:
            print("Curl failed, trying urllib...")
            import urllib.request
            urllib.request.urlretrieve(url, zip_file)

    except Exception as e:
        print(f"Download failed: {e}")
        return False

    if not Path(zip_file).exists():
        print("Download failed")
        return False

    print("Extracting...")
    try:
        shutil.unpack_archive(zip_file, ".")
    except Exception as e:
        print(f"Extract failed: {e}")
        return False

    # Rename folder
    for item in Path(".").iterdir():
        if item.is_dir() and item.name.startswith("ffmpeg-"):
            if Path("ffmpeg").exists():
                shutil.rmtree("ffmpeg")
            item.rename("ffmpeg")
            break

    Path(zip_file).unlink()

    # Add to PATH
    ffmpeg_bin = Path.cwd() / "ffmpeg" / "bin"
    old_path = os.environ.get("PATH", "")
    new_path = f"{ffmpeg_bin};{old_path}"
    os.system(f'setx PATH "{new_path}"')

    print("\nInstallation complete!")
    print(f"FFmpeg installed at: {ffmpeg_bin}")
    print("Please restart your terminal.\n")
    return True

def main():
    os.chdir(Path(__file__).parent)

    print("=" * 50)
    print("   FFmpeg Installer")
    print("=" * 50)

    # Check if already installed
    if (Path("ffmpeg") / "bin" / "ffmpeg.exe").exists():
        print("\nFFmpeg already installed!")
        return 0

    choice = input("\nOption 1: Auto download\nOption 2: Manual installation\n\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        if download_ffmpeg():
            return 0
        else:
            return 1
    elif choice == "2":
        print("\nManual installation steps:")
        print("1. Visit: https://ffmpeg.org/download.html")
        print("2. Download Windows build")
        print(f"3. Extract to: {Path.cwd()}/ffmpeg")
        print(f"4. Ensure this file exists: {Path.cwd()}/ffmpeg/bin/ffmpeg.exe\n")
        return 0
    else:
        print("Invalid choice")
        return 1

if __name__ == "__main__":
    sys.exit(main())
