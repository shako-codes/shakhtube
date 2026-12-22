import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run_output(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode:
        raise RuntimeError(
            f"Command failed: {' '.join(map(str, command))}\n"
            f"{result.stderr.strip()}"
        )

    return result.stdout


def get_dependencies(binary):
    lines = run_output(["otool", "-L", str(binary)]).splitlines()[1:]

    return [
        line.strip().split(" (compatibility version", 1)[0]
        for line in lines
    ]


def get_rpaths(binary):
    lines = run_output(["otool", "-l", str(binary)]).splitlines()
    rpaths = []

    for index, line in enumerate(lines):
        if line.strip() != "cmd LC_RPATH":
            continue

        for candidate in lines[index + 1:index + 4]:
            match = re.search(r"path (.+?) \(offset ", candidate)

            if match:
                rpaths.append(match.group(1))
                break

    return rpaths


def expand_runtime_path(runtime_path, binary, executable):
    if runtime_path.startswith("@loader_path/"):
        return binary.parent / runtime_path.removeprefix("@loader_path/")

    if runtime_path.startswith("@executable_path/"):
        return executable.parent / runtime_path.removeprefix(
            "@executable_path/"
        )

    if runtime_path.startswith("/"):
        return Path(runtime_path)

    raise RuntimeError(
        f"Unsupported runtime library path: {runtime_path}"
    )


def resolve_dependency(binary, dependency, executable):
    if dependency.startswith(("/System/Library/", "/usr/lib/")):
        return None

    if dependency.startswith("@rpath/"):
        suffix = dependency.removeprefix("@rpath/")

        for runtime_path in get_rpaths(binary):
            candidate = (
                expand_runtime_path(runtime_path, binary, executable) /
                suffix
            )

            if candidate.exists():
                return candidate.resolve()

        raise FileNotFoundError(
            f"Could not resolve {dependency} required by {binary}."
        )

    if dependency.startswith("/"):
        candidate = Path(dependency)
    else:
        candidate = expand_runtime_path(
            dependency,
            binary,
            executable
        )

    if not candidate.exists():
        raise FileNotFoundError(
            f"Could not find {dependency} required by {binary}."
        )

    return candidate.resolve()


def bundle_ffmpeg_runtime(source_tools, app, architecture):
    app_resources = app / "Contents" / "Resources"
    runtime_directory = (
        app_resources / "binaries" / f"macos-{architecture}"
    )
    sources = {
        binary.resolve(): binary.resolve()
        for binary in source_tools
    }
    queue = [
        (binary.resolve(), binary.resolve())
        for binary in source_tools
    ]

    while queue:
        binary, executable = queue.pop()

        for dependency in get_dependencies(binary):
            resolved = resolve_dependency(
                binary,
                dependency,
                executable
            )

            if resolved is None or resolved in sources:
                continue

            sources[resolved] = executable
            queue.append((resolved, executable))

    source_by_name = {}

    for source in sources:
        previous = source_by_name.get(source.name)

        if previous is not None and previous != source:
            raise RuntimeError(
                "FFmpeg dependency filenames collide: "
                f"{previous} and {source}."
            )

        source_by_name[source.name] = source

    if runtime_directory.exists():
        shutil.rmtree(runtime_directory)

    runtime_directory.mkdir(parents=True)
    copied = {}

    for source in sources:
        destination = runtime_directory / source.name
        shutil.copy2(source, destination)
        copied[source] = destination

    for source, destination in copied.items():
        executable = sources[source]

        for dependency in get_dependencies(source):
            resolved = resolve_dependency(
                source,
                dependency,
                executable
            )

            if resolved is None:
                continue

            run_output([
                "install_name_tool",
                "-change",
                dependency,
                f"@loader_path/{resolved.name}",
                str(destination)
            ])

        if len(run_output(["otool", "-D", str(destination)]).splitlines()) > 1:
            run_output([
                "install_name_tool",
                "-id",
                f"@loader_path/{source.name}",
                str(destination)
            ])

    for destination in copied.values():
        if destination.name in ("ffmpeg", "ffprobe"):
            destination.chmod(
                destination.stat().st_mode | 0o111
            )

        run_output([
            "codesign",
            "--force",
            "--sign",
            "-",
            str(destination)
        ])

    for name in ("ffmpeg", "ffprobe"):
        binary = runtime_directory / name
        result = subprocess.run(
            [str(binary), "-version"],
            capture_output=True,
            text=True
        )

        if result.returncode:
            raise RuntimeError(
                f"Bundled {name} failed to run:\n"
                f"{result.stderr.strip()}"
            )

    run_output([
        "codesign",
        "--force",
        "--sign",
        "-",
        str(app)
    ])

    run_output([
        "codesign",
        "--verify",
        "--deep",
        "--strict",
        str(app)
    ])


def main():

    if sys.platform != "darwin":
        raise RuntimeError(
            "This build script is intended for macOS."
        )

    architecture = platform.machine()
    binaries = ROOT / "binaries" / f"macos-{architecture}"
    source_tools = [
        binaries / "ffmpeg",
        binaries / "ffprobe"
    ]

    if not all(binary.is_file() for binary in source_tools):
        source_tools = [
            Path(shutil.which(name) or "")
            for name in ("ffmpeg", "ffprobe")
        ]

        if not all(binary.is_file() for binary in source_tools):
            raise FileNotFoundError(
                f"Missing FFmpeg and FFprobe for {architecture}. "
                f"Provide them in {binaries} or install them on PATH."
            )

    required_sounds = [
        "download-start.wav",
        "download-complete.wav",
        "link-detected.wav"
    ]

    for filename in required_sounds:

        path = ROOT / "assets" / "sounds" / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Missing sound file: {filename}"
            )

    for binary in source_tools:
        binary.chmod(0o755)

    command = [
        sys.executable,
        "-m",
        "PyInstaller",

        "--noconfirm",
        "--clean",
        "--windowed",
        "--onedir",

        "--name",
        "ShakhTube",

        "--osx-bundle-identifier",
        "ge.shako.shakhtube",

        "--add-data",
        f"{ROOT / 'assets'}:assets",

        "--hidden-import",
        "yt_dlp",

        "--hidden-import",
        "PySide6.QtMultimedia",

        str(ROOT / "src" / "main.py")
    ]

    icon = ROOT / "assets" / "icons" / "shakhtube.icns"

    if icon.exists():

        command.extend([
            "--icon",
            str(icon)
        ])

    subprocess.run(
        command,
        cwd=ROOT,
        check=True
    )

    app = ROOT / "dist" / "ShakhTube.app"
    bundle_ffmpeg_runtime(source_tools, app, architecture)

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "build_dmg.py")
        ],
        cwd=ROOT,
        check=True
    )

    print("\nShakhTube 2.0.0 build completed.")

    print(
        f"Application: {ROOT / 'dist' / 'ShakhTube.app'}"
    )
    dmg = ROOT / f"ShakhTube-macos-{architecture}.dmg"
    print(
        f"Disk image: {dmg}"
    )


if __name__ == "__main__":
    main()