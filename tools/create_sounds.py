import math
import wave
import struct
from pathlib import Path


OUTPUT_DIR = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "sounds"
)

SAMPLE_RATE = 44100


def create_sound(
    filename,
    notes,
    volume=0.25,
    timbre="sine",
    note_gap=0.02
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    samples = []

    for note_index, (frequency, duration) in enumerate(notes):

        count = int(SAMPLE_RATE * duration)

        for i in range(count):

            t = i / SAMPLE_RATE
            phase = 2 * math.pi * frequency * t

            fade_in = min(1.0, t / 0.01)

            fade_out = min(
                1.0,
                (duration - t) / 0.05
            )

            envelope = min(fade_in, fade_out)

            if timbre == "triangle":
                tone = 2 / math.pi * math.asin(math.sin(phase))
            elif timbre == "chime":
                tone = (
                    math.sin(phase)
                    + 0.24 * math.sin(2 * phase)
                    + 0.08 * math.sin(3 * phase)
                )
            else:
                tone = math.sin(phase)

            value = tone * volume * envelope

            samples.append(
                int(value * 32767)
            )

        if note_index < len(notes) - 1:
            samples.extend(
                [0] * int(SAMPLE_RATE * note_gap)
            )

    output_path = OUTPUT_DIR / filename

    with wave.open(str(output_path), "wb") as audio:

        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(SAMPLE_RATE)

        frames = b"".join(
            struct.pack("<h", sample)
            for sample in samples
        )

        audio.writeframes(frames)

    print(f"Created: {output_path}")


def main():

    # A warm, low two-note cue when a download starts.
    create_sound(
        "download-start.wav",
        [
            (392, 0.09),
            (523, 0.12)
        ],
        volume=0.20,
        timbre="triangle"
    )

    # A brighter three-note chime when a download completes.
    create_sound(
        "download-complete.wav",
        [
            (659, 0.12),
            (784, 0.14),
            (1047, 0.26)
        ],
        volume=0.22,
        timbre="chime",
        note_gap=0.025
    )

    # A quiet, descending two-note suggestion when a link is detected.
    create_sound(
        "link-detected.wav",
        [
            (988, 0.055),
            (784, 0.075)
        ],
        volume=0.12,
        note_gap=0.015
    )

    print("\nAll three sound files were created.")


if __name__ == "__main__":
    main()