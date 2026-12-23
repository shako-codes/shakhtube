# ShakhTube

A minimalist YouTube downloading application for macOS.

## Version

2.0.0: Glass Edition

## Features

- Download videos in MP4 format.
- Download audio in MP3 format.
- Choose video quality.
- Choose MP3 bitrate.
- Automatically detect copied YouTube links.
- Persistent application preferences.
- Download progress tracking.
- Download history.
- Custom application sounds.
- First-launch onboarding.
- Bundled FFmpeg and FFprobe.

## Installing from a DMG

The DMG contains the complete application, including its Python runtime,
PySide6, yt-dlp, FFmpeg, and FFprobe. You do not need to install Python,
Homebrew, FFmpeg, or any other requirements separately.

1. Download the DMG that matches your Mac: `arm64` for Apple silicon or
   `x86_64` for Intel.
2. Open the downloaded DMG.
3. Drag `ShakhTube.app` onto the `Applications` shortcut in the DMG window.
4. Eject the mounted ShakhTube disk image, then open ShakhTube from
   Applications.

The current build is ad-hoc signed, so macOS may block its first launch.
Copy the app to Applications before opening it. If macOS blocks it, use
System Settings > Privacy & Security > Open Anyway (authenticate if asked),
then open the app again from Applications. Right-click > Open is an
alternative approval path. If the warning keeps returning, the build needs
an Apple Developer ID signature and notarization; that requires the
developer's signing credentials and cannot be done by the DMG itself.

## Requirements

The following tools are only needed to develop or build ShakhTube. They are
not needed to install or run the app from a DMG.

- macOS
- macOS 14.4 or later for the current packaged Qt runtime
- Python 3.12 or later for development
- FFmpeg and FFprobe binaries for packaging
- Xcode Command Line Tools for bundling FFmpeg's macOS libraries

## Development

Clone the repository:

```bash
git clone https://github.com/shako-codes/shakhtube.git
cd shakhtube
```

Run the app from the repository root:

```bash
./.venv/bin/python -m src.main
```

## Build for macOS

With FFmpeg and FFprobe for your Mac's architecture in
`binaries/macos-<architecture>` (or installed on `PATH`) and Xcode Command
Line Tools installed, run:

```bash
./.venv/bin/python build.py
```

This builds `dist/ShakhTube.app` and a branded
`ShakhTube-macos-<architecture>.dmg` installer with a drag-to-Applications
layout. The release workflow builds separate ARM64 and Intel (`x86_64`) DMGs.
Use the workflow builds for distribution: it builds on macOS 15 with Python
3.12. A local build can bundle a Python framework that requires the newer
macOS version it was built for, making the DMG incompatible with older Macs.
FFmpeg and its macOS libraries are placed in the app's Resources folder with
isolated library paths to avoid conflicts with Qt's media libraries.
