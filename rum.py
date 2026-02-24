#!/usr/bin/env python3
"""Rum - atabaque mestre com frases variadas e flam."""
from common import load

samples = {
    'O': load('rum_open'),
    'S': load('bongo_hi_slap'),
}

# O=open(abafado)  S=slap  .=silêncio
# Todas as batidas levam flam (dobra)

gains = {'O': 0.9, 'S': 0.4}

FLAM_MS = 37
FLAM_GAIN = 0.7

# =============================================
# FRASES (cada uma = 8 slots = 1 ciclo do Lê)
# =============================================
frases = {
    'base':     ['O', '.', '.', '.', 'S', '.', '.', '.'],
    'dobra':    ['O', '.', 'O', '.', 'S', '.', '.', '.'],
    'chamada':  ['O', '.', 'S', '.', 'O', '.', 'S', '.'],
    'corrido':  ['O', '.', 'O', '.', 'O', '.', 'S', '.'],
    'resposta': ['S', '.', '.', '.', 'O', '.', '.', '.'],
    'virada':   ['O', '.', 'S', '.', 'S', '.', 'O', '.'],
}

# Desenvolvimento: sequência de frases ao longo do tempo
# Cada entrada = 1 frase de 8 slots (2 frases por ciclo mestre)
# Começa simples, vai crescendo, volta pra base
desenvolvimento = [
    # Entrada - só base (ciclos 4-5 do mestre, 4 frases)
    'base', 'base', 'base', 'base',
    # Primeira variação (ciclos 6-7, 4 frases)
    'base', 'dobra', 'base', 'base',
    # Esquenta (ciclos 8-9)
    'base', 'dobra', 'base', 'resposta',
    # Chamada (ciclos 10-11)
    'chamada', 'base', 'dobra', 'base',
    # Desenvolvimento (ciclos 12-13)
    'base', 'corrido', 'chamada', 'base',
    # Clímax (ciclos 14-15)
    'corrido', 'chamada', 'virada', 'base',
    # Volta (ciclos 16-17)
    'base', 'dobra', 'base', 'base',
    # Segundo desenvolvimento (ciclos 18-19)
    'chamada', 'corrido', 'virada', 'resposta',
]

# Pattern padrão (base) pra compatibilidade
pattern = frases['base']

if __name__ == '__main__':
    from common import mix_and_play, OUT_DIR
    # Sozinho: monta o desenvolvimento completo como um pattern longo
    full_pattern = []
    for nome in desenvolvimento:
        full_pattern.extend(frases[nome])
    print("Frases do desenvolvimento:")
    for i in range(0, len(desenvolvimento), 2):
        pair = desenvolvimento[i:i+2]
        print(f"  Ciclo {i//2}: {' + '.join(pair)}")
    print()
    mix_and_play(full_pattern, samples, gains, f"{OUT_DIR}/rum_mix.wav",
                 repeats=4, flam_ms=FLAM_MS, flam_gain=FLAM_GAIN)
