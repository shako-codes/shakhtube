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

## Requirements

- macOS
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
FFmpeg and its macOS libraries are placed in the app's Resources folder with
isolated library paths to avoid conflicts with Qt's media libraries.
