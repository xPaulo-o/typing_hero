"""
sfx.py - Efeitos sonoros sintetizados por código (sem arquivos de áudio).

Cada som é uma sequência de notas (frequência em Hz, duração em ms, onda).
Frequência 0 = silêncio. Os sons são gerados na primeira vez que são tocados.
"""

import array
import math

import pygame

# nome -> (volume, [(freq, ms, onda), ...])
_SOUNDS = {
    # Acordes ascendentes ao chegar na área de trabalho
    "startup": (0.35, [(523, 130, "sine"), (659, 130, "sine"), (784, 130, "sine"), (1047, 600, "sine")]),
    # Buzina curta de erro (palavra errada / perdida)
    "error": (0.22, [(220, 90, "square"), (0, 15, "sine"), (165, 150, "square")]),
    # Parada crítica: game over
    "critical": (0.28, [(392, 130, "square"), (330, 130, "square"), (262, 130, "square"), (196, 450, "square")]),
    # Fase concluída
    "tada": (0.35, [(523, 100, "sine"), (659, 100, "sine"), (784, 100, "sine"), (1047, 400, "sine")]),
}

_cache = {}


def _build(volume, notes):
    init = pygame.mixer.get_init()
    if not init:
        return None
    rate, fmt, channels = init
    if fmt != -16:          # só geramos áudio de 16 bits (o padrão do pygame)
        return None

    samples = array.array("h")
    for freq, ms, wave in notes:
        n = int(rate * ms / 1000)
        for i in range(n):
            if freq == 0:
                value = 0
            else:
                phase = 2 * math.pi * freq * (i / rate)
                s = math.sin(phase)
                if wave == "square":
                    s = 0.6 if s >= 0 else -0.6
                attack = min(1.0, i / (rate * 0.004))
                decay = (1.0 - i / n) ** 0.7
                value = int(32767 * volume * s * attack * decay)
            for _ in range(channels):
                samples.append(value)
    try:
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except pygame.error:
        return None


def play(name):
    """Toca um efeito pelo nome ('startup', 'error', 'critical', 'tada'). Nunca levanta erro."""
    if name not in _cache:
        spec = _SOUNDS.get(name)
        _cache[name] = _build(*spec) if spec else None
    sound = _cache[name]
    if sound:
        sound.play()
