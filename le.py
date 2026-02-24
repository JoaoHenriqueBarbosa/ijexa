#!/usr/bin/env python3
"""Lê sozinho."""
from common import load

samples = {
    'S': load('le_slap'),
    'O': load('le_open'),
}

# S=slap  O=open  .=silêncio
pattern = ['S', '.', 'O', '.', 'S', '.', '.', '.']

gains = {'S': 1.5, 'O': 1.5}

if __name__ == '__main__':
    from common import mix_and_play, OUT_DIR
    mix_and_play(pattern, samples, gains, f"{OUT_DIR}/le_mix.wav")
