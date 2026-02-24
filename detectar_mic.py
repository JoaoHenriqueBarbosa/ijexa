#!/usr/bin/env python3
"""Detecta batidas do áudio do microfone."""
import soundfile as sf
import numpy as np

y, sr = sf.read('/home/john/hobbies/music/samples/mic.wav', dtype='float32')
if y.ndim > 1:
    y = y.mean(axis=1)

print(f"Áudio: {len(y)/sr:.1f}s @ {sr}Hz")
print(f"Max: {np.max(np.abs(y)):.3f}  RMS: {np.sqrt(np.mean(y**2)):.4f}")

# Onset detection via energia
hop = int(sr * 0.005)  # 5ms
win = int(sr * 0.015)  # 15ms

energy = []
for i in range(0, len(y) - win, hop):
    energy.append(np.sqrt(np.mean(y[i:i+win] ** 2)))
energy = np.array(energy)
energy = energy / energy.max()

# Threshold adaptativo
threshold = 0.25
min_gap_ms = 60
min_gap_frames = int(min_gap_ms / 5)

onsets = []
i = 0
while i < len(energy) - 1:
    if energy[i] > threshold and (i == 0 or energy[i] >= energy[i-1]):
        peak = i
        while peak < len(energy) - 1 and energy[peak + 1] >= energy[peak]:
            peak += 1
        onset_time = peak * hop / sr
        if not onsets or (onset_time - onsets[-1]) > min_gap_ms / 1000:
            onsets.append(onset_time)
        i = peak + min_gap_frames
    else:
        i += 1

print(f"\nOnsets: {len(onsets)}")
if len(onsets) > 1:
    intervals = np.diff(onsets) * 1000
    print(f"\nTodos os onsets:")
    for i, t in enumerate(onsets):
        gap = f"  (+{intervals[i-1]:.0f}ms)" if i > 0 else ""
        print(f"  {i+1:3d}: {t:.3f}s{gap}")

    print(f"\nIntervalos (ms):")
    print(f"  Min: {np.min(intervals):.0f}  Max: {np.max(intervals):.0f}")
    print(f"  Média: {np.mean(intervals):.0f}  Mediana: {np.median(intervals):.0f}")

    # Histograma simples dos intervalos
    print(f"\nDistribuição de intervalos:")
    bins = [0, 100, 150, 200, 300, 400, 600, 1000, 5000]
    for j in range(len(bins)-1):
        count = np.sum((intervals >= bins[j]) & (intervals < bins[j+1]))
        if count > 0:
            bar = '#' * count
            print(f"  {bins[j]:4d}-{bins[j+1]:4d}ms: {count:3d} {bar}")

    # Tenta achar ciclo repetitivo
    # Procura gaps longos (> 2x mediana) que separam ciclos
    med = np.median(intervals)
    big_gaps = np.where(intervals > med * 2.5)[0]
    print(f"\nGaps grandes (>{med*2.5:.0f}ms): {len(big_gaps)}")
    for g in big_gaps:
        print(f"  Onset {g+1}→{g+2}: {intervals[g]:.0f}ms")
