# Ijexá

Toque de Ijexá (Candomblé) feito em Python puro com samples reais.

Cada instrumento é um módulo independente que pode ser tocado sozinho ou combinado no mix final.

## Instrumentos

| Instrumento | Pattern | Slots | Arquivo |
|-------------|---------|-------|---------|
| **Agogô** | `A A . G . G G . A . A . G . G .` | 16 | `agogo.py` |
| **Caxixi** | `X . . . X . . .` | 8 | `caxixi.py` |
| **Lê** | `S . O . S . . .` | 8 | `le.py` |
| **Rumpi** | `O . S . S . . O` | 8 | `rumpi.py` |
| **Rum** | `O . . . S . . .` (com flam) | 8 | `rum.py` |

Todos os instrumentos compartilham o mesmo slot de **149ms**. O ciclo mestre é o do agogô (16 slots = 2384ms). Os instrumentos de 8 slots repetem 2x por ciclo mestre.

## Entrada escalonada

No mix completo (`ijexá.py`), os instrumentos entram um a um:

```
Ciclo 0 ── Agogô
Ciclo 1 ── + Caxixi
Ciclo 2 ── + Lê
Ciclo 3 ── + Rumpi
Ciclo 4 ── + Rum (com flam)
```

## Como rodar

```bash
python -m venv .venv
.venv/bin/pip install numpy soundfile scipy

# Mix completo
.venv/bin/python ijexá.py

# Instrumento individual
.venv/bin/python le.py
.venv/bin/python rum.py
```

Precisa de `pw-play` (PipeWire) para tocar o áudio.

## Samples

Os samples ficam em `~/.local/share/SuperCollider/downloaded-quarks/Dirt-Samples/atabaque/` e vêm do [Freesound](https://freesound.org/).

## Estrutura

```
common.py   ── load(), constantes, mix_and_play()
le.py       ── Lê (slap + open)
agogo.py    ── Agogô (hi + low)
rumpi.py    ── Rumpi (bongô low + hi)
caxixi.py   ── Caxixi
rum.py      ── Rum (open + slap, com flam de 37ms)
ijexá.py    ── Composição final, importa todos os módulos
```

## Utilitários

- `fix_agogo.py` -- Lowpass 5kHz nos samples do agogô
- `fix_caxixi.py` -- Highpass 800Hz no sample do caxixi
- `detectar_mic.py` -- Detecção de batidas via gravação de microfone
