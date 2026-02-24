# Ijexá

Toque de Ijexá (Candomblé) feito em Python puro com samples reais.

Cada instrumento é um módulo independente que pode ser tocado sozinho ou combinado no mix final. O Rum, como atabaque mestre, toca frases variadas ao longo do tempo em vez de repetir um padrão fixo.

## Instrumentos

| Instrumento | Pattern | Slots | Arquivo |
|-------------|---------|-------|---------|
| **Agogô** | `A A . G . G G . A . A . G . G .` | 16 | `agogo.py` |
| **Caxixi** | `X . . . X . . .` | 8 | `caxixi.py` |
| **Lê** | `S . O . S . . .` | 8 | `le.py` |
| **Rumpi** | `O . S . S . . O` | 8 | `rumpi.py` |
| **Rum** | Frases variadas (com flam) | 8 | `rum.py` |

Todos os instrumentos compartilham o mesmo slot de **149ms**. O ciclo mestre é o do agogô (16 slots = 2384ms). Os instrumentos de 8 slots repetem 2x por ciclo mestre.

## Frases do Rum

O Rum é o atabaque mestre. Em vez de repetir um padrão fixo, ele toca uma sequência de frases que se desenvolve ao longo do tempo:

| Frase | Pattern | Função |
|-------|---------|--------|
| **base** | `O . . . S . . .` | Padrão fundamental |
| **dobra** | `O . O . S . . .` | Repete o open antes do slap |
| **chamada** | `O . S . O . S .` | Chama o orixá/dançarino |
| **corrido** | `O . O . O . S .` | Sequência movimentada |
| **resposta** | `S . . . O . . .` | Inversão da base |
| **virada** | `O . S . S . O .` | Marca transição |

Todas as batidas do Rum levam **flam** (dobra de 37ms entre as duas mãos).

O desenvolvimento segue uma curva: começa só com a base, introduz variações gradualmente, chega num clímax com chamadas e viradas, e volta pra base.

## Humanização

Cada batida de todos os instrumentos recebe variações sutis que simulam um percussionista humano:

- **Micro-timing**: ±12ms de desvio aleatório no tempo de cada batida
- **Dinâmica**: ±15% de variação no volume de cada batida

Seed fixa para reprodutibilidade.

## Masterização

O mix final passa por uma cadeia de efeitos (`master.py`) que dá corpo e ambiência:

| Efeito | O que faz |
|--------|-----------|
| **Tape saturation** | Saturação suave (tanh) que adiciona harmônicos pares, dando calor analógico |
| **Room reverb** | Reverb algorítmico (Schroeder) com comb + allpass filters e absorção de agudos |
| **Vinyl noise** | Ruído rosa bem sutil, tipo chão de vinil |
| **Stereo width** | Alarga a imagem estéreo via processamento mid/side |

## Entrada escalonada

No mix completo (`ijexá.py`), os instrumentos entram um a um:

```
Ciclo 0 ── Agogô
Ciclo 1 ── + Caxixi
Ciclo 2 ── + Lê
Ciclo 3 ── + Rumpi
Ciclo 4 ── + Rum (com frases)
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

Os samples estão em `samples/atabaque/` e vêm do [Freesound](https://freesound.org/). Alguns passaram por filtragem (lowpass no agogô, highpass no caxixi) para soar mais natural.

## Estrutura

```
common.py   ── load(), constantes, humanização, mix_and_play()
le.py       ── Lê (slap + open)
agogo.py    ── Agogô (hi + low)
rumpi.py    ── Rumpi (bongô low + hi)
caxixi.py   ── Caxixi
rum.py      ── Rum (frases, flam de 37ms)
master.py   ── Masterização (saturation, reverb, noise, stereo)
ijexá.py    ── Composição final, importa todos os módulos
```

## Utilitários

- `fix_agogo.py` -- Lowpass 5kHz nos samples do agogô
- `fix_caxixi.py` -- Highpass 800Hz no sample do caxixi
- `detectar_mic.py` -- Detecção de batidas via gravação de microfone
