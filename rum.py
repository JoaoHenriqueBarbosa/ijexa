#!/usr/bin/env python3
"""Rum sozinho - com flam nos dois sons."""
from common import load

samples = {
    'O': load('rum_open'),
    'S': load('bongo_hi_slap'),
}

# O=open(abafado)  S=slap  .=silêncio
pattern = ['O', '.', '.', '.', 'S', '.', '.', '.']

gains = {'O': 0.9, 'S': 0.4}

FLAM_MS = 37
FLAM_GAIN = 0.7

if __name__ == '__main__':
    from common import mix_and_play
    mix_and_play(pattern, samples, gains, "/home/john/hobbies/music/samples/rum_mix.wav",
                 flam_ms=FLAM_MS, flam_gain=FLAM_GAIN)
