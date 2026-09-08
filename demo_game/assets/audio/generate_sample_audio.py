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

    # 8. Ambience Stadium Cheering (Distant crowd cheering / roar)
    def ambience_cheering(t: float, dur: float) -> float:
        crowd1 = math.sin(2.0 * math.pi * 180.0 * t) * 0.15
        crowd2 = math.sin(2.0 * math.pi * 320.0 * t) * 0.1
        crowd3 = math.sin(2.0 * math.pi * 480.0 * t + 0.5) * 0.08
        swell = 0.6 + 0.4 * math.sin(2.0 * math.pi * 0.5 * t)
        noise = (math.sin(2.0 * math.pi * 750.0 * t) * math.sin(2.0 * math.pi * 12.0 * t)) * 0.05
        return (crowd1 + crowd2 + crowd3 + noise) * swell

    generate_wav(file_path=base_dir / "ambience/cheering.wav", duration_sec=4.0, generator_fn=ambience_cheering)

    # 9. SFX Bat Chirp (High-pitched flutter & chirping)
    def sfx_bat_chirp(t: float, dur: float) -> float:
        # Rapid FM chirp modulation
        chirp_pulse = math.sin(2.0 * math.pi * 3.0 * t)
        pulse_env = max(0.0, chirp_pulse) ** 2
        carrier_freq = 2400.0 + 800.0 * math.sin(2.0 * math.pi * 35.0 * t)
        tone = math.sin(2.0 * math.pi * carrier_freq * t)
        wing_flutter = math.sin(2.0 * math.pi * 18.0 * t) * 0.15
        return (tone * pulse_env * 0.4) + wing_flutter

    generate_wav(file_path=base_dir / "sfx/bat_chirp.wav", duration_sec=2.0, generator_fn=sfx_bat_chirp)

    print("All sample audio assets generated successfully in demo_game/assets/audio/")


if __name__ == "__main__":
    main()

