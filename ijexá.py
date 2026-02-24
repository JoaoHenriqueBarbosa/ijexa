#!/usr/bin/env python3
"""
IJEXÁ - Player Python puro com samples reais.
Roda: .venv/bin/python ijexá.py
Ctrl+C pra parar.
"""
import numpy as np
import soundfile as sf
import subprocess

from common import SR, SLOT_MS, OUT_DIR, place_hit
from master import mastering_chain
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
]

RUM_ENTRADA = 4  # ciclo mestre onde o rum entra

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
flam_frames = int(rum.FLAM_MS / 1000 * SR)
flam_tracks = {'Rum'}

# Display
print(f"Slot: {SLOT_MS}ms")
for name, mod, entrada in tracks:
    pat = mod.pattern
    cycle_ms = SLOT_MS * len(pat)
    print(f"  {name:8s} ({len(pat):2d} slots, {cycle_ms}ms, entra ciclo {entrada}): {' '.join(pat)}")

# Display rum com frases
rum_frases_usadas = sorted(set(rum.desenvolvimento))
print(f"  {'Rum':8s} ( 8 slots, {SLOT_MS*8}ms, entra ciclo {RUM_ENTRADA}): desenvolvimento com {len(rum.desenvolvimento)} frases")
for nome in rum_frases_usadas:
    print(f"    {nome:10s}: {' '.join(rum.frases[nome])}")
print(f"Total: {total_frames/SR:.0f}s")

# =============================================
# MIXA TRACKS FIXOS (agogô, caxixi, lê, rumpi)
# =============================================
print("\nMixando...")
for name, mod, entrada in tracks:
    pat = mod.pattern
    samples = mod.samples
    gains = mod.gains
    subdiv = len(pat)
    cycle = subdiv * slot_frames
    start_frame = entrada * master_cycle
    reps = total_frames // cycle + 1
    for rep in range(reps):
        for i, hit in enumerate(pat):
            if hit != '.':
                s = samples[hit]
                g = gains[hit]
                start = start_frame + rep * cycle + i * slot_frames
                if start >= total_frames:
                    break
                place_hit(buf, s, g, start, total_frames)

# =============================================
# MIXA RUM COM DESENVOLVIMENTO
# =============================================
rum_start_frame = RUM_ENTRADA * master_cycle
rum_cycle = 8 * slot_frames  # cada frase = 8 slots
frase_idx = 0

frame = rum_start_frame
while frame < total_frames:
    # Pega a frase atual (cicla se acabar o desenvolvimento)
    nome = rum.desenvolvimento[frase_idx % len(rum.desenvolvimento)]
    pat = rum.frases[nome]

    for i, hit in enumerate(pat):
        if hit != '.':
            s = rum.samples[hit]
            g = rum.gains[hit]
            start = frame + i * slot_frames
            if start >= total_frames:
                break
            pos = place_hit(buf, s, g, start, total_frames)
            # Flam
            place_hit(buf, s, g * rum.FLAM_GAIN, pos + flam_frames, total_frames)

    frame += rum_cycle
    frase_idx += 1

peak = np.max(np.abs(buf))
if peak > 1.0:
    buf /= peak

buf = mastering_chain(buf, SR)

out_path = f"{OUT_DIR}/ijexá_mix.wav"
sf.write(out_path, buf, SR)
print(f"Salvo: {out_path}")
print("Tocando... Ctrl+C pra parar.")

try:
    proc = subprocess.Popen(['pw-play', out_path])
    proc.wait()
except KeyboardInterrupt:
    proc.kill()
    print("\nParou.")
