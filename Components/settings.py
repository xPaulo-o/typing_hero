import os
import sys

from win95 import LOGICAL_W as WIDTH, LOGICAL_H as HEIGHT   # resolução lógica do jogo (960x540)

# Diretório base do projeto (um nível acima de Components/)
if getattr(sys, "frozen", False):
    PROJECT_DIR = sys._MEIPASS
else:
    PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Cores usadas pela lógica do jogo (o visual Win95 fica em win95.py)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)

# Define se o jogo deve iniciar em tela cheia (F11 alterna durante o jogo)
FULLSCREEN_MODE = True

# Efeitos do visual Windows 95
SHOW_BOOT_SCREEN = True      # Tela "Iniciando o Windows..." ao abrir o jogo (qualquer tecla pula)
ERROR_POPUPS = True          # Janelinhas de erro ao errar/perder uma palavra
ERROR_POPUP_MS = 1100        # Quanto tempo cada janelinha de erro fica na tela

# As velocidades das fases (fases.py) foram pensadas para uma tela de 1080 px de altura.
# O jogo agora roda em 540 px lógicos, então a velocidade é escalada para manter o mesmo ritmo.
REFERENCE_HEIGHT = 1080
SPEED_SCALE = HEIGHT / REFERENCE_HEIGHT

WORD_SPAWN_INTERVAL_MS = 3000  # Muda a cada quanto tempo a palavra vai aparecer Exemplo: uma nova palavra a cada 3 segundos
WORD_INITIAL_Y_OFFSET = 66     # Altura onde as palavras nascem (logo abaixo do painel superior)

# Pontuação e Barra de Energia
BASE_SCORE_PER_WORD = 1               # Pontuação padrão por palavra
SPECIAL_WORD_BONUS_SCORE = 10         # Pontos por palavra especial
COMBO_MAX_MULTIPLIER_BASE = 4         # Combo normal máximo: x4
BONUS_MODE_COMBO_ADDITION = 10        # Combo x10 extra ao acertar palavra especial
ENERGY_GAIN_ON_CORRECT = 10           # Energia ganha ao acertar uma palavra
ENERGY_LOSS_ON_INCORRECT = 15         # Energia perdida ao errar
ENERGY_LOSS_ON_MISS = 5               # Energia perdida ao deixar palavra cair
INITIAL_ENERGY = 50                   # Energia inicial
MAX_ENERGY = 100                      # Energia máxima
MIN_ENERGY_FOR_GAME_OVER = 0          # Quando chegar a esse valor, game over

# Palavras especiais
SPECIAL_WORD_CHANCE = 0.1             # 10% de chance da palavra ser especial

# Tempo em milissegundos para a música atingir o ponto de aceleração
MUSIC_ACCELERATION_TIME_MS = 126600

# Áudio
MUSIC_MENU_PATH = os.path.join(PROJECT_DIR, "sounds", "audio_menu.mp3")
BUTTON_CLICK_SOUND_PATH = os.path.join(PROJECT_DIR, "sounds", "click.ogg")
MUSIC_GAMEPLAY_PATH = os.path.join(PROJECT_DIR, "sounds", "gameplay_music.mp3")

# Ícone da janela
WINDOW_ICON_PATH = os.path.join(PROJECT_DIR, "img", "TypingHero_Minimal.png")

# Efeitos extras
BSOD_ON_GAME_OVER = True       # Tela azul antes da caixa de "Game over"
LOW_ENERGY_POPUPS = True       # Janelinhas de erro se multiplicam quando a energia está baixa
LOW_ENERGY_THRESHOLD = 0.30    # Abaixo dessa fração da energia máxima as janelinhas começam a surgir
MAX_LOW_ENERGY_POPUPS = 8      # Máximo de janelinhas "grudadas" ao mesmo tempo (clique em OK/X fecha)
