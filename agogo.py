#!/usr/bin/env python3
"""Agogô sozinho."""
from common import load

samples = {
    'A': load('agogo_hi'),
    'G': load('agogo_low'),
}

# A=agudo  G=grave  .=silêncio
pattern = ['A', 'A', '.', 'G', '.', 'G', 'G', '.', 'A', '.', 'A', '.', 'G', '.', 'G', '.']

gains = {'A': 0.12, 'G': 0.12}

if __name__ == '__main__':
    from common import mix_and_play, OUT_DIR
    mix_and_play(pattern, samples, gains, f"{OUT_DIR}/agogo_mix.wav")
