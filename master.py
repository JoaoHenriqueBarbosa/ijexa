#!/usr/bin/env python3
"""Cadeia de masterização com aceleração GPU (CuPy/CUDA)."""
import numpy as np
from scipy.signal import butter, sosfilt

try:
    import cupy as cp
    from cupyx.scipy.signal import fftconvolve as gpu_fftconvolve
    GPU = True
except ImportError:
    GPU = False


def _make_room_ir(sr, decay=0.15):
    """Gera impulse response de sala usando reflexões + cauda difusa.
    Sem comb filters = sem ressonâncias metálicas."""
    ir_length = int(0.25 * sr)  # 250ms
    ir = np.zeros(ir_length, dtype='float32')

    # Reflexões iniciais (early reflections) - delays irregulares de paredes/teto
    # Tempos em ms e ganhos decrescentes (mais longe = mais fraco)
    reflections = [
        (11, 0.6), (17, 0.5), (23, 0.4), (31, 0.35),
        (41, 0.25), (53, 0.2), (67, 0.15), (79, 0.1),
        (97, 0.08), (113, 0.05),
    ]
    for delay_ms, g in reflections:
        pos = int(delay_ms / 1000 * sr)
        if pos < ir_length:
            ir[pos] = g

    # Cauda difusa: ruído filtrado com envelope exponencial decrescente
    rng = np.random.default_rng(77)
    tail_start = int(0.04 * sr)  # começa em 40ms
    tail = rng.normal(0, 1, ir_length).astype('float32')

    # Envelope exponencial
    t = np.arange(ir_length, dtype='float32') / sr
    envelope = np.exp(-t / (decay * 0.3)) * 0.3
    envelope[:tail_start] = 0  # sem cauda antes das reflexões
    tail *= envelope

    ir += tail

    # Lowpass pesado - sala absorve agudos, tira o metálico
    sos = butter(3, 2000, btype='lowpass', fs=sr, output='sos')
    ir = sosfilt(sos, ir).astype('float32')

    # Normaliza
    peak = np.max(np.abs(ir))
    if peak > 0:
        ir /= peak

    return ir


def tape_saturation(buf, drive=0.4):
    """Saturação tipo fita: tanh suave que adiciona harmônicos pares."""
    if GPU:
        b = cp.asarray(buf)
        driven = b * (1.0 + drive * 3)
        saturated = cp.tanh(driven)
        result = b * (1.0 - drive) + saturated * drive
        return cp.asnumpy(result)
    else:
        driven = buf * (1.0 + drive * 3)
        saturated = np.tanh(driven)
        return buf * (1.0 - drive) + saturated * drive


def room_reverb(buf, sr, decay=0.15, wet=0.08):
    """Reverb natural via convolução com IR de sala."""
    ir = _make_room_ir(sr, decay=decay)

    if GPU:
        ir_gpu = cp.asarray(ir)
        out = np.zeros_like(buf)
        for ch in range(buf.shape[1]):
            sig = cp.asarray(buf[:, ch])
            convolved = gpu_fftconvolve(sig, ir_gpu, mode='full')[:len(buf)]
            out[:, ch] = cp.asnumpy(convolved)
    else:
        from scipy.signal import fftconvolve
        out = np.zeros_like(buf)
        for ch in range(buf.shape[1]):
            out[:, ch] = fftconvolve(buf[:, ch], ir, mode='full')[:len(buf)]

    return buf + out * wet


def vinyl_noise(buf, sr, level=0.002):
    """Ruído rosa sutil tipo vinil."""
    if GPU:
        rng = cp.random.default_rng(123)
        white = rng.normal(0, 1, len(buf), dtype='float32')
        white_cpu = cp.asnumpy(white)
    else:
        rng = np.random.default_rng(123)
        white_cpu = rng.normal(0, 1, len(buf)).astype('float32')

    sos = butter(2, 2000, btype='lowpass', fs=sr, output='sos')
    pink = sosfilt(sos, white_cpu).astype('float32')
    pink = pink / (np.max(np.abs(pink)) + 1e-8) * level

    return buf + np.column_stack([pink, pink])


def stereo_width(buf, width=0.15):
    """Alarga a imagem estéreo via mid/side."""
    if GPU:
        b = cp.asarray(buf)
        mid = (b[:, 0] + b[:, 1]) / 2
        side = (b[:, 0] - b[:, 1]) / 2
        side *= (1.0 + width)
        return cp.asnumpy(cp.column_stack([mid + side, mid - side]))
    else:
        mid = (buf[:, 0] + buf[:, 1]) / 2
        side = (buf[:, 0] - buf[:, 1]) / 2
        side *= (1.0 + width)
        return np.column_stack([mid + side, mid - side])


def mastering_chain(buf, sr, saturation=0.12, reverb_decay=0.1, reverb_wet=0.05,
                    noise_level=0.001, width=0.1):
    """Cadeia completa de masterização."""
    print(f"Masterizando... ({'GPU' if GPU else 'CPU'})")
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
