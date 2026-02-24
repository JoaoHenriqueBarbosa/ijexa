#!/usr/bin/env python3
"""Filtra o agudo excessivo do agogô."""
import soundfile as sf
import numpy as np
from scipy.signal import butter, sosfilt

import os
SAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples", "atabaque")

for name in ['agogo_hi', 'agogo_low']:
    y, sr = sf.read(f"{SAMPLES_DIR}/{name}.wav", dtype='float32')
    # Lowpass a 3000Hz pra tirar o brilho excessivo
    sos = butter(4, 5000, btype='lowpass', fs=sr, output='sos')
    if y.ndim == 1:
        filtered = sosfilt(sos, y).astype('float32')
    else:
        filtered = np.column_stack([sosfilt(sos, y[:, c]).astype('float32') for c in range(y.shape[1])])
    sf.write(f"{SAMPLES_DIR}/{name}.wav", filtered, sr)
    print(f"{name}: filtrado (lowpass 3kHz)")
