#!/usr/bin/env python3
import os
import sys
import subprocess
import time
from pathlib import Path

def check_ffmpeg():
    """Check if FFmpeg is available"""
    # Check local FFmpeg first
    ffmpeg_path = Path(__file__).parent / "ffmpeg" / "bin" / "ffmpeg.exe"
    if ffmpeg_path.exists():
        env_bin = str(ffmpeg_path.parent)
        os.environ["PATH"] = env_bin + ";" + os.environ.get("PATH", "")
        return True

    # Try system FFmpeg
    result = subprocess.run(
        ["ffmpeg", "-version"],
        capture_output=True
    )
    return result.returncode == 0

def main():
    os.chdir(Path(__file__).parent)

    # Get port from environment (Railway sets this)
    port = int(os.environ.get("PORT", 5000))
    is_production = os.environ.get("RAILWAY_ENVIRONMENT") is not None

    if not is_production:
        # Local development
        print("\n" + "=" * 50)
        print("   meme - Video to Audio Converter")
        print("=" * 50)
        print("\nChecking dependencies...")

        if not check_ffmpeg():
            print("Error: FFmpeg not found")
            print("Please install FFmpeg: https://ffmpeg.org/download.html")
            input("Press Enter to exit...")
            return 1

        print("Checking Flask...")
        try:
            import flask
        except ImportError:
            print("Installing Flask...")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"],
                check=True
            )

        print("\n" + "=" * 50)
        print("Server running on http://localhost:5000")
        print("Press Ctrl+C to stop\n")
    else:
        # Production (Railway)
        print(f"Starting meme server on port {port}")

    try:
        # Import and run Flask app
        from server import app
        app.run(debug=False, host="0.0.0.0", port=port, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\nServer stopped")
        return 0
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())


