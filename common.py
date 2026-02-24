#!/usr/bin/env python3
"""Código compartilhado entre os instrumentos do Ijexá."""
import os
import soundfile as sf
import numpy as np
import subprocess

SAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples", "atabaque")
SR = 48000
SLOT_MS = 149


def load(name):
    data, sr = sf.read(f"{SAMPLES_DIR}/{name}.wav", dtype='float32')
    if sr != SR:
        ratio = SR / sr
        n = int(len(data) * ratio)
        idx = np.clip((np.arange(n) / ratio).astype(int), 0, len(data) - 1)
        data = data[idx]
    if data.ndim == 1:
        data = np.column_stack([data, data])
    return data


OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")


def mix_and_play(pattern, samples, gains, out_path, repeats=40, flam_ms=0, flam_gain=0.7):
    """Mixa um instrumento sozinho e toca."""
    slot_frames = int(SLOT_MS / 1000 * SR)
    flam_frames = int(flam_ms / 1000 * SR) if flam_ms else 0
    cycle_frames = slot_frames * len(pattern)
    total_frames = cycle_frames * repeats
    buf = np.zeros((total_frames, 2), dtype='float32')

    print(f"Pattern: {' '.join(pattern)}")
    print(f"Slots: {len(pattern)}  |  Slot: {SLOT_MS}ms  |  Ciclo: {SLOT_MS * len(pattern)}ms")
    if flam_ms:
        print(f"Flam: {flam_ms}ms")
    print(f"Total: {total_frames/SR:.0f}s")

    for rep in range(repeats):
        for i, hit in enumerate(pattern):
            if hit != '.':
                s = samples[hit]
                g = gains[hit]
                start = rep * cycle_frames + i * slot_frames
                end = min(start + len(s), total_frames)
                buf[start:end] += s[:end-start] * g
                if flam_frames:
                    start2 = start + flam_frames
                    end2 = min(start2 + len(s), total_frames)
                    buf[start2:end2] += s[:end2-start2] * (g * flam_gain)

    peak = np.max(np.abs(buf))
    if peak > 1.0:
        buf /= peak

    sf.write(out_path, buf, SR)
    print("Tocando...")

    try:
        proc = subprocess.Popen(['pw-play', out_path])
        proc.wait()
    except KeyboardInterrupt:
        proc.kill()
        print("\nParou.")
