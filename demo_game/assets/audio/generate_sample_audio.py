"""Synthetic generation of CC0 sample audio assets (WAV) for Point & Click demo game."""

import math
import struct
import wave
from collections.abc import Callable
from pathlib import Path


def generate_wav(
    *,
    file_path: Path,
    duration_sec: float,
    sample_rate: int = 22050,
    generator_fn: Callable[[float], float],
) -> None:
    """Generate a 16-bit mono PCM WAV file using a sample generator function."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    num_samples = int(duration_sec * sample_rate)
    with wave.open(str(file_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        frames = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            val = generator_fn(t, duration_sec)
            val = max(-1.0, min(1.0, val))
            sample = int(val * 32767)
            frames.extend(struct.pack("<h", sample))
        wav.writeframes(frames)


def main() -> None:
    """Generate sample audio assets for demo_game."""
    base_dir = Path("demo_game/assets/audio")

    # 1. UI Click Sound
    def ui_click(t: float, dur: float) -> float:
        freq = 880.0
        env = math.exp(-t * 40.0)
        return math.sin(2.0 * math.pi * freq * t) * env * 0.5

    generate_wav(file_path=base_dir / "ui/click.wav", duration_sec=0.1, generator_fn=ui_click)

    # 2. SFX Door Open (creaking pitch slide)
    def sfx_door(t: float, dur: float) -> float:
        freq = 150.0 + 80.0 * math.sin(2.0 * math.pi * 5.0 * t)
        env = math.sin(math.pi * (t / dur))
        return math.sin(2.0 * math.pi * freq * t) * env * 0.4

    generate_wav(file_path=base_dir / "sfx/door_open.wav", duration_sec=0.6, generator_fn=sfx_door)

    # 3. SFX Item Pickup
    def sfx_pickup(t: float, dur: float) -> float:
        freq = 440.0 + 600.0 * (t / dur)
        env = math.exp(-t * 12.0)
        return math.sin(2.0 * math.pi * freq * t) * env * 0.5

    generate_wav(file_path=base_dir / "sfx/item_pickup.wav", duration_sec=0.25, generator_fn=sfx_pickup)

    # 4. Success Jingle (Major triad arpeggio)
    def jingle_success(t: float, dur: float) -> float:
        notes = [523.25, 659.25, 783.99, 1046.50]  # C5, E5, G5, C6
        idx = min(len(notes) - 1, int(t / (dur / len(notes))))
        freq = notes[idx]
        local_t = t % (dur / len(notes))
        env = math.exp(-local_t * 6.0)
        return (math.sin(2.0 * math.pi * freq * t) + 0.3 * math.sin(4.0 * math.pi * freq * t)) * env * 0.9

    generate_wav(file_path=base_dir / "jingles/puzzle_solved.wav", duration_sec=0.8, generator_fn=jingle_success)

    # 5. Failure / Cannot-Do Jingle (Descending dissonant buzz)
    def jingle_failure(t: float, dur: float) -> float:
        freq = 220.0 - 60.0 * (t / dur)
        env = math.exp(-t * 4.0)
        return (math.sin(2.0 * math.pi * freq * t) + 0.5 * math.sin(2.0 * math.pi * (freq * 1.05) * t)) * env * 0.85

    generate_wav(file_path=base_dir / "jingles/cannot_do.wav", duration_sec=0.4, generator_fn=jingle_failure)

    # 6. Ambience Loop (Gentle atmospheric city wind)
    def ambience_wind(t: float, dur: float) -> float:
        # Low frequency gentle wind modulation
        base = math.sin(2.0 * math.pi * 90.0 * t) * 0.2
        mod = 0.5 + 0.5 * math.sin(2.0 * math.pi * 0.3 * t)
        hiss = (math.sin(2.0 * math.pi * 240.0 * t) + math.sin(2.0 * math.pi * 310.0 * t)) * 0.08
        return (base + hiss) * mod

    generate_wav(file_path=base_dir / "ambience/city_wind.wav", duration_sec=4.0, generator_fn=ambience_wind)

    # 7. Background Music Theme (Retro Mystery Arpeggio Loop)
    def music_mystery(t: float, dur: float) -> float:
        # 4-bar simple bass & arpeggio progression (A minor -> F -> C -> G)
        pattern = [220.0, 261.63, 329.63, 440.0, 174.61, 220.0, 261.63, 349.23]
        step = int(t * 4) % len(pattern)
        freq = pattern[step]
        local_t = (t * 4) % 1.0
        env = math.exp(-local_t * 3.5)
        lead = math.sin(2.0 * math.pi * freq * t) * env * 0.3
        bass_freq = 110.0 if step < 4 else 87.31
        bass = math.sin(2.0 * math.pi * bass_freq * t) * 0.2
        return lead + bass

    generate_wav(file_path=base_dir / "music/mystery_theme.wav", duration_sec=6.0, generator_fn=music_mystery)

    print("All sample audio assets generated successfully in demo_game/assets/audio/")


if __name__ == "__main__":
    main()
