#!/usr/bin/env python3
"""Caxixi sozinho."""
from common import load

samples = {
    'X': load('caxixi'),
}

# X=hit  .=silêncio
pattern = ['X', '.', '.', '.', 'X', '.', '.', '.']

gains = {'X': 0.5}

if __name__ == '__main__':
    from common import mix_and_play
    mix_and_play(pattern, samples, gains, "/home/john/hobbies/music/samples/caxixi_mix.wav")
