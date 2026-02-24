#!/usr/bin/env python3
"""Filtra o grave do caxixi pra tirar o 'tum'."""
import soundfile as sf
import numpy as np
from scipy.signal import butter, sosfilt

SAMPLES_DIR = "/home/john/.local/share/SuperCollider/downloaded-quarks/Dirt-Samples/atabaque"

y, sr = sf.read(f"{SAMPLES_DIR}/caxixi.wav", dtype='float32')
print(f"Original: {len(y)/sr:.2f}s @ {sr}Hz")

# Highpass filter a 800Hz pra tirar o grave
sos = butter(4, 800, btype='highpass', fs=sr, output='sos')
if y.ndim == 1:
    filtered = sosfilt(sos, y).astype('float32')
else:
    filtered = np.column_stack([sosfilt(sos, y[:, c]).astype('float32') for c in range(y.shape[1])])

sf.write(f"{SAMPLES_DIR}/caxixi.wav", filtered, sr)
print("Filtrado! Grave removido.")
