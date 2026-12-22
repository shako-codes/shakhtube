from src.services import runtime_paths


def test_get_binary_path_uses_current_architecture(monkeypatch, tmp_path):
    arm_binary = tmp_path / "binaries" / "macos-arm64" / "ffmpeg"
    intel_binary = tmp_path / "binaries" / "macos-x86_64" / "ffmpeg"
    arm_binary.parent.mkdir(parents=True)
    intel_binary.parent.mkdir(parents=True)
    arm_binary.touch()
    intel_binary.touch()

    monkeypatch.setattr(
        runtime_paths.platform,
        "machine",
        lambda: "x86_64"
    )
    monkeypatch.setattr(
        runtime_paths,
        "resource_path",
        lambda *parts: tmp_path.joinpath(*parts)
    )

    assert runtime_paths.get_binary_path("ffmpeg") == intel_binary
