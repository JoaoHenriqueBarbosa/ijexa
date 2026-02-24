#!/usr/bin/env python3
"""Rumpi sozinho."""
from common import load

samples = {
    'O': load('bongo_low'),
    'S': load('bongo_hi'),
}

# O=open  S=slap  .=silêncio
pattern = ['O', '.', 'S', '.', 'S', '.', '.', 'O']

gains = {'O': 0.7, 'S': 0.7}

if __name__ == '__main__':
    from common import mix_and_play
    mix_and_play(pattern, samples, gains, "/home/john/hobbies/music/samples/rumpi_mix.wav")
