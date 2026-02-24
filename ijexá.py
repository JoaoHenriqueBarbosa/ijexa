#!/usr/bin/env python3
"""
IJEXÁ - Player Python puro com samples reais.
Roda: .venv/bin/python ijexá.py
Ctrl+C pra parar.
"""
import numpy as np
import soundfile as sf
import subprocess

from common import SR, SLOT_MS
import le
import agogo
import rumpi
import caxixi
import rum

# =============================================
# TRACKS - (nome, módulo, entrada em ciclos do agogô)
# =============================================
tracks = [
    ('Agogô',  agogo,  0),
    ('Caxixi', caxixi, 1),
    ('Lê',     le,     2),
    ('Rumpi',  rumpi,  3),
    ('Rum',    rum,    4),
]

# =============================================
# MIXA
# =============================================
REPEATS = 20
slot_frames = int(SLOT_MS / 1000 * SR)

# Ciclo mestre = agogô (16 slots, o maior)
master_cycle = 16 * slot_frames
total_frames = master_cycle * REPEATS
buf = np.zeros((total_frames, 2), dtype='float32')

# Flam
FLAM_MS = rum.FLAM_MS
FLAM_GAIN = rum.FLAM_GAIN
flam_frames = int(FLAM_MS / 1000 * SR)
flam_tracks = {'Rum'}

# Display
print(f"Slot: {SLOT_MS}ms")
labels = {
    'agogo_hi': 'A', 'agogo_lo': 'G', 'le_open': 'O', 'le_slap': 'S',
    'caxixi': 'C', 'rum': 'R', 'rumpi': 'O', 'rumpi_slap': 'S',
}
for name, mod, entrada in tracks:
    pat = mod.pattern
    cycle_ms = SLOT_MS * len(pat)
    # Mapeia keys do pattern pra nomes de sample pra display
    sample_names = {k: list(mod.samples[k].shape) for k in mod.samples}
    print(f"  {name:8s} ({len(pat):2d} slots, {cycle_ms}ms, entra ciclo {entrada}): {' '.join(p if p == '.' else p for p in pat)}")
print(f"Total: {total_frames/SR:.0f}s")

print("\nMixando...")
for name, mod, entrada in tracks:
    pat = mod.pattern
    samples = mod.samples
    gains = mod.gains
    subdiv = len(pat)
    cycle = subdiv * slot_frames
    start_frame = entrada * master_cycle
    has_flam = name in flam_tracks
    reps = total_frames // cycle + 1
    for rep in range(reps):
        for i, hit in enumerate(pat):
            if hit != '.':
                s = samples[hit]
                g = gains[hit]
                start = start_frame + rep * cycle + i * slot_frames
                if start >= total_frames:
                    break
                end = min(start + len(s), total_frames)
                buf[start:end] += s[:end-start] * g
                if has_flam:
                    start2 = start + flam_frames
                    end2 = min(start2 + len(s), total_frames)
                    buf[start2:end2] += s[:end2-start2] * (g * FLAM_GAIN)

peak = np.max(np.abs(buf))
if peak > 1.0:
    buf /= peak

out_path = "/home/john/hobbies/music/samples/ijexá_mix.wav"
sf.write(out_path, buf, SR)
print(f"Salvo: {out_path}")
print("Tocando... Ctrl+C pra parar.")

try:
    proc = subprocess.Popen(['pw-play', out_path])
    proc.wait()
except KeyboardInterrupt:
    proc.kill()
    print("\nParou.")
