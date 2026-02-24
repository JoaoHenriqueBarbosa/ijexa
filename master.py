#!/usr/bin/env python3
"""Cadeia de masterização: saturation, reverb, vinyl noise, stereo width."""
import numpy as np
from scipy.signal import butter, sosfilt, lfilter


def tape_saturation(buf, drive=0.4):
    """Saturação tipo fita: tanh suave que adiciona harmônicos pares (calor).
    drive: 0.0 = limpo, 1.0 = bem saturado."""
    driven = buf * (1.0 + drive * 3)
    saturated = np.tanh(driven)
    return buf * (1.0 - drive) + saturated * drive


def room_reverb(buf, sr, decay=0.3, wet=0.15):
    """Reverb simples com multi-tap delay + feedback via IIR.
    Rápido: usa lfilter vetorizado em vez de loops Python."""
    out = np.zeros_like(buf)

    # Multi-tap delays simulando reflexões de sala
    taps_ms = [23, 29, 37, 43, 53, 67]
    tap_gains = [0.4, 0.35, 0.3, 0.25, 0.2, 0.15]

    for delay_ms, g in zip(taps_ms, tap_gains):
        delay_samples = int(delay_ms / 1000 * sr)
        # IIR comb: y[n] = x[n] + g * y[n-d]
        # Transfer: H(z) = 1 / (1 - g*z^-d)
        a = np.zeros(delay_samples + 1)
        a[0] = 1.0
        a[delay_samples] = -g * decay
        b = np.array([1.0])
        for ch in range(buf.shape[1]):
            out[:, ch] += lfilter(b, a, buf[:, ch])

    out /= len(taps_ms)

    # Allpass pra difusão (também vetorizado)
    for delay_ms in [5, 7, 11]:
        d = int(delay_ms / 1000 * sr)
        g_ap = 0.5
        # Allpass: H(z) = (g + z^-d) / (1 + g*z^-d)
        b_ap = np.zeros(d + 1)
        b_ap[0] = g_ap
        b_ap[d] = 1.0
        a_ap = np.zeros(d + 1)
        a_ap[0] = 1.0
        a_ap[d] = g_ap
        for ch in range(out.shape[1]):
            out[:, ch] = lfilter(b_ap, a_ap, out[:, ch])

    # Leve lowpass no reverb (salas absorvem agudos)
    sos = butter(2, 4000, btype='lowpass', fs=sr, output='sos')
    for ch in range(out.shape[1]):
        out[:, ch] = sosfilt(sos, out[:, ch])

    return buf + out * wet


def vinyl_noise(buf, sr, level=0.003):
    """Ruído rosa sutil tipo vinil."""
    rng = np.random.default_rng(123)
    white = rng.normal(0, 1, len(buf)).astype('float32')

    # Filtro pra aproximar ruído rosa
    sos = butter(2, 2000, btype='lowpass', fs=sr, output='sos')
    pink = sosfilt(sos, white).astype('float32')
    pink = pink / (np.max(np.abs(pink)) + 1e-8) * level

    noise = np.column_stack([pink, pink])
    return buf + noise


def stereo_width(buf, width=0.2):
    """Alarga a imagem estéreo via mid/side."""
    mid = (buf[:, 0] + buf[:, 1]) / 2
    side = (buf[:, 0] - buf[:, 1]) / 2
    side *= (1.0 + width)
    return np.column_stack([mid + side, mid - side])


def mastering_chain(buf, sr, saturation=0.35, reverb_decay=0.25, reverb_wet=0.12,
                    noise_level=0.003, width=0.2):
    """Cadeia completa de masterização."""
    print("Masterizando...")
    print(f"  Tape saturation: drive={saturation}")
    buf = tape_saturation(buf, drive=saturation)

    print(f"  Room reverb: decay={reverb_decay}, wet={reverb_wet}")
    buf = room_reverb(buf, sr, decay=reverb_decay, wet=reverb_wet)

    print(f"  Vinyl noise: level={noise_level}")
    buf = vinyl_noise(buf, sr, level=noise_level)

    print(f"  Stereo width: {width}")
    buf = stereo_width(buf, width=width)

    # Normaliza final
    peak = np.max(np.abs(buf))
    if peak > 0.95:
        buf = buf / peak * 0.95

    return buf
