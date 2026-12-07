import pygame
import random
import sys
import unicodedata

import win95 as ui
import sfx
from lang import t, set_language, get_language, LANGUAGES
from words_i18n import WORDS
from settings import *
from fases import fases  # Importa o dicionário de fases
from gamedata import load_game_data, save_game_data  # Importa as funções de save/load
from performance import performance_monitor, detect_hardware_capabilities

pygame.init()
pygame.mixer.init()

try:
    BUTTON_CLICK_SOUND = pygame.mixer.Sound(BUTTON_CLICK_SOUND_PATH)
except pygame.error as e:
    print(f"Erro ao carregar som de clique: {e}")
    BUTTON_CLICK_SOUND = None

# Detecta hardware (antes de criar a janela, enquanto Info() ainda reporta o desktop real)
hardware_info = detect_hardware_capabilities()
target_fps = hardware_info["suggested_fps"]
performance_monitor.target_fps = target_fps
print(f"Hardware detectado: {hardware_info['tier']} - FPS alvo: {target_fps}")

# O jogo é desenhado em 960x540 e o Pygame escala (pixels grandes, estilo retrô).
# O mouse já chega em coordenadas lógicas graças à flag SCALED.
_flags = pygame.SCALED | pygame.RESIZABLE
if FULLSCREEN_MODE:
    _flags |= pygame.FULLSCREEN
try:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), _flags)
except pygame.error:
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Typing Hero")
try:
    pygame.display.set_icon(pygame.image.load(WINDOW_ICON_PATH))
except (pygame.error, FileNotFoundError) as e:
    print(f"Erro ao carregar o ícone da janela: {e}")
clock = pygame.time.Clock()

game_data = load_game_data()
unlocked_fases = game_data.get("unlocked_fases", [1])  # Começa com a fase 1 desbloqueada
set_language(game_data.get("language", "pt"))

# Recordes separados por idioma: {"pt": {"1": 120, ...}, "en": {...}, "es": {...}}
# Saves antigos tinham um único "max_scores" ({"1": 120, ...}); eles passam a contar como português.
if "max_scores_by_lang" not in game_data:
    old = game_data.pop("max_scores", {})
    game_data["max_scores_by_lang"] = {"pt": old} if old else {}
    save_game_data(game_data)
max_scores_by_lang = game_data["max_scores_by_lang"]


def lang_scores():
    """Recordes do idioma selecionado (cada idioma tem os seus)."""
    return max_scores_by_lang.setdefault(get_language(), {})

fase_atual = 1
NEW_WORD_EVENT = pygame.USEREVENT + 1

try:
    pygame.mixer.music.load(MUSIC_MENU_PATH)
except pygame.error as e:
    print(f"Erro ao carregar música do menu: {e}")


# ==========================================================================
# Palavras por idioma
# ==========================================================================
def get_word_pool(fase):
    """
    Português usa as listas de fases.py. Inglês/Espanhol usam words_i18n.py com o MESMO
    tamanho de palavra da fase (fase 3 = palavras de 5 letras, etc.).
    """
    data = fases[fase]
    lang = get_language()
    if lang == "pt" or lang not in WORDS:
        return data["palavras"]
    lengths = sorted({len(w) for w in data["palavras"]})
    table = WORDS[lang]
    if len(lengths) == 1:
        return list(table.get(lengths[0], [])) or data["palavras"]
    pool = []
    for n in lengths:  # fase mista (última): um pouco de cada tamanho
        pool.extend(table.get(n, [])[:25])
    return pool or data["palavras"]


def save_language(code):
    set_language(code)
    game_data["language"] = code
    save_game_data(game_data)


# ==========================================================================
# Áudio
# ==========================================================================
def play_menu_music():
    try:
        pygame.mixer.music.load(MUSIC_MENU_PATH)
        pygame.mixer.music.play(-1)
    except pygame.error as e:
        print(f"Erro ao carregar ou tocar música do menu: {e}")


def stop_music():
    """Para qualquer música que esteja tocando."""
    pygame.mixer.music.stop()


def play_button_click_sound():
    """Toca o som do clique do botão, se disponível."""
    if BUTTON_CLICK_SOUND:
        BUTTON_CLICK_SOUND.play()


# ==========================================================================
# Palavras que caem (cada uma é uma janelinha do Windows 98)
# ==========================================================================
def new_word(word_pool, min_speed, max_speed):
    word = random.choice(word_pool)
    is_special = random.random() < SPECIAL_WORD_CHANCE

    wfont = ui.get_font(16)
    tfont = ui.get_font(11, True)
    title = t("bonus_title") if is_special else random.choice(t("word_titles"))
    w = max(wfont.size(word)[0] + 26, tfont.size(title)[0] + 34)
    h = 2 + 14 + 2 + wfont.get_height() + 14 + 2

    return {
        "word": word,
        "title": title,
        "x": random.randint(10, WIDTH - w - 10),
        "y": float(WORD_INITIAL_Y_OFFSET),
        "w": w,
        "h": h,
        "speed": random.randint(min_speed, max_speed) * SPEED_SCALE,  # Usa as velocidades da fase
        "special": is_special,
    }


def draw_word(word, typed):
    rect = pygame.Rect(word["x"], int(word["y"]), word["w"], word["h"])
    parts = ui.draw_window(
        screen, rect, word["title"], controls=("close",), compact=True,
        title_color=ui.PURPLE if word["special"] else ui.NAVY,
    )
    font = ui.get_font(16)
    text = word["word"]
    total_w = font.size(text)[0]
    x = parts.client.centerx - total_w // 2
    y = parts.client.centery - font.get_height() // 2

    # Letras já digitadas ficam em azul
    done = len(typed) if typed and text.startswith(typed) else 0
    if done:
        prefix_w = font.size(text[:done])[0]
        ui.draw_text(screen, text[:done], font, ui.BLUE, (x, y))
        ui.draw_text(screen, text[done:], font, ui.BLACK, (x + prefix_w, y))
    else:
        ui.draw_text(screen, text, font, ui.BLACK, (x, y))


def spawn_error_popup(popups, message, floor_y, sticky=False):
    """
    Cria uma janelinha de erro. Normal: some sozinha em ~1 s (máx. 4).
    sticky (energia baixa): fica até clicar em OK/X, ou até a energia se recuperar.
    """
    if not ERROR_POPUPS and not sticky:
        return
    w, h = 280, 86
    x = random.randint(20, WIDTH - w - 20)
    y = random.randint(WORD_INITIAL_Y_OFFSET + 20, max(WORD_INITIAL_Y_OFFSET + 21, floor_y - h - 20))
    rect = pygame.Rect(x, y, w, h)
    parts = ui.window_parts(rect, controls=("close",))
    c = parts.client
    popups.append({"rect": rect, "msg": message, "title": random.choice(t("error_titles")),
                   "born": pygame.time.get_ticks(), "sticky": sticky,
                   "ok": pygame.Rect(c.right - 70, c.bottom - 28, 60, 22), "close": parts.close})
    limit = MAX_LOW_ENERGY_POPUPS if sticky else 4
    same = [p for p in popups if p["sticky"] == sticky]
    for old in same[:-limit]:
        popups.remove(old)


def click_error_popups(popups, pos):
    """Clique em OK ou no X fecha a janelinha (a de cima primeiro). Retorna True se fechou alguma."""
    for p in reversed(popups):
        if p["ok"].collidepoint(pos) or (p["close"] and p["close"].collidepoint(pos)):
            popups.remove(p)
            return True
    return False


def draw_error_popups(popups):
    now = pygame.time.get_ticks()
    popups[:] = [p for p in popups if p["sticky"] or now - p["born"] < ERROR_POPUP_MS]
    font = ui.get_font(13)
    for p in popups:
        parts = ui.draw_window(screen, p["rect"], p["title"], controls=("close",))
        c = parts.client
        ui.draw_icon(screen, "error", (c.x + 10, c.y + 10))
        ui.draw_text(screen, ui.fit_text(p["msg"], font, c.w - 64), font, ui.BLACK, (c.x + 54, c.y + 12))
        ok = ui.Button(p["ok"], t("ok"), default=True)
        ok.draw(screen, font)


def draw_hud(score, bar_value, bonus_mode, combo):
    bold = ui.get_font(14, True)

    # Placar
    p = ui.draw_window(screen, (8, 8, 200, 52), t("scoreboard"), icon="app")
    ui.draw_text(screen, t("points", score=score), bold, ui.BLACK, p.client.center, anchor="center")

    # Fase / combo
    p = ui.draw_window(screen, (WIDTH // 2 - 100, 8, 200, 52), t("level_n", n=fase_atual), icon="folder")
    if bonus_mode:
        ui.draw_text(screen, t("bonus_mode"), bold, ui.DARK_RED, p.client.center, anchor="center")
    elif combo >= 1:
        mult = min(combo // 10 + 1, COMBO_MAX_MULTIPLIER_BASE)
        ui.draw_text(screen, t("combo", mult=mult), bold, ui.NAVY, p.client.center, anchor="center")
    else:
        ui.draw_text(screen, t("combo_none"), ui.get_font(13), ui.SHADOW, p.client.center, anchor="center")

    # Energia
    p = ui.draw_window(screen, (WIDTH - 308, 8, 300, 52), t("energy"), icon="computer")
    bar_color = ui.GOLD if bonus_mode else (ui.DARK_RED if bar_value <= MAX_ENERGY * 0.25 else ui.NAVY)
    ui.draw_progress(screen, p.client.inflate(-12, -10), bar_value, MAX_ENERGY, bar_color)


# ==========================================================================
# Diálogos (Pausa, Game Over, Fase concluída)
# ==========================================================================
def draw_game_over(final_score):
    choice = ui.message_box(
        screen, clock, t("gameover_title"),
        [t("final_score", score=final_score), "", t("energy_zero")],
        icon="error", buttons=[t("restart_level"), t("main_menu")],
        default=0, cancel=1, on_click=play_button_click_sound,
    )
    return "game" if choice == 0 else "menu"


def pause_menu():
    pygame.mixer.music.pause()  # Pausa a música ao entrar no menu de pausa

    choice = ui.message_box(
        screen, clock, t("paused_title"),
        [t("paused_text"), "", t("paused_ask")],
        icon="info", buttons=[t("resume"), t("restart_level"), t("main_menu")],
        default=0, cancel=0, on_click=play_button_click_sound,
    )
    if choice == 0:
        pygame.mixer.music.unpause()  # Retoma a música
        return "resume"
    pygame.mixer.music.stop()
    return "restart" if choice == 1 else "menu"


def draw_fase_concluida(score):
    choice = ui.message_box(
        screen, clock, t("done_title"),
        [t("done_text"), "", t("score_line", score=score)],
        icon="info", buttons=[t("select_level"), t("restart_level"), t("main_menu")],
        default=0, cancel=2, on_click=play_button_click_sound,
    )
    return ("levels", "restart", "menu")[choice]


def language_dialog():
    """Janela "Idioma" com botões de rádio. Retorna True se o idioma mudou."""
    background = screen.copy()
    font = ui.get_font(13)
    codes = [code for code, _ in LANGUAGES]
    selected = codes.index(get_language()) if get_language() in codes else 0

    w, h = 300, 190
    rect = pygame.Rect((WIDTH - w) // 2, (HEIGHT - ui.TASKBAR_H - h) // 2, w, h)
    parts = ui.window_parts(rect, controls=("close",))
    c = parts.client
    row_rects = [pygame.Rect(c.x + 24, c.y + 36 + i * 26, c.w - 48, 22) for i in range(len(codes))]
    ok_btn = ui.Button((c.right - 10 - 80 * 2 - 8, c.bottom - 12 - 24, 80, 24), t("ok"), default=True)
    cancel_btn = ui.Button((c.right - 10 - 80, c.bottom - 12 - 24, 80, 24), t("cancel"))
    drag = ui.WindowDrag(rect, ("close",), row_rects + [ok_btn.rect, cancel_btn.rect])

    while True:
        parts = ui.window_parts(rect, controls=("close",))
        c = parts.client
        screen.blit(background, (0, 0))
        ui.draw_window(screen, rect, t("language_title"), icon="computer", controls=("close",))
        ui.draw_text(screen, t("language_prompt"), font, ui.BLACK, (c.x + 12, c.y + 10))
        for i, (code, name) in enumerate(LANGUAGES):
            rr = row_rects[i]
            ui.draw_radio(screen, (rr.x + 8, rr.centery), i == selected)
            ui.draw_text(screen, name, font, ui.BLACK, (rr.x + 26, rr.centery - font.get_height() // 2))
            if i == selected:
                ui.dotted_rect(screen, pygame.Rect(rr.x + 22, rr.y, font.size(name)[0] + 8, rr.h))
        ok_btn.draw(screen, font)
        cancel_btn.draw(screen, font)
        pygame.display.flip()

        for event in pygame.event.get():
            if ui.process_system_event(event) or drag.handle(event):
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(codes)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(codes)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    play_button_click_sound()
                    changed = codes[selected] != get_language()
                    if changed:
                        save_language(codes[selected])
                    return changed
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rr in enumerate(row_rects):
                    if rr.collidepoint(event.pos):
                        selected = i
                if parts.close and parts.close.collidepoint(event.pos):
                    return False
            if ok_btn.handle(event):
                play_button_click_sound()
                changed = codes[selected] != get_language()
                if changed:
                    save_language(codes[selected])
                return changed
            if cancel_btn.handle(event):
                play_button_click_sound()
                return False
        clock.tick(60)


# ==========================================================================
# Gameplay
# ==========================================================================
def _save_progress(score):
    """Salva o recorde (no idioma atual) e desbloqueia a próxima fase (mesma regra de antes)."""
    scores = lang_scores()
    if score > scores.get(str(fase_atual), 0):
        scores[str(fase_atual)] = score
        save_game_data(game_data)

    if score > 0 and (fase_atual + 1) in fases and (fase_atual + 1) not in unlocked_fases:
        unlocked_fases.append(fase_atual + 1)
        unlocked_fases.sort()
        game_data["unlocked_fases"] = unlocked_fases
        save_game_data(game_data)


def main_game():
    try:
        return _play_level()
    finally:
        pygame.time.set_timer(NEW_WORD_EVENT, 0)  # não deixa o timer vivo fora da fase


def _play_level():
    global fase_atual

    falling_words = []
    error_popups = []
    last_low_spawn = 0
    input_text = ""
    score = 0
    bar_value = INITIAL_ENERGY
    bonus_mode = False
    combo = 0

    stop_music()

    # Pega as configurações da fase atual do dicionário 'fases'
    if fase_atual not in fases:
        print(f"Erro: Fase {fase_atual} não encontrada no dicionário de fases. Voltando para a Fase 1.")
        fase_atual = 1
    current_fase_data = fases[fase_atual]

    word_list = get_word_pool(fase_atual)
    current_min_speed = current_fase_data["min_speed"]
    current_max_speed = current_fase_data["max_speed"]

    # Variável para controlar se a velocidade já foi acelerada
    accelerated_speed = False

    # Variáveis para controle do backspace contínuo
    backspace_held = False
    backspace_timer = 0
    initial_backspace_delay = 300  # ms antes de começar a apagar continuamente
    repeat_backspace_interval = 50  # ms entre cada apagada contínua

    # Carrega e toca a música da gameplay
    try:
        pygame.mixer.music.load(MUSIC_GAMEPLAY_PATH)
        pygame.mixer.music.play()
    except pygame.error as e:
        print(f"Erro ao carregar ou tocar música da gameplay: {e}")

    pygame.time.set_timer(NEW_WORD_EVENT, WORD_SPAWN_INTERVAL_MS)

    # Janela de entrada (também serve de "chão": a palavra que encosta nela conta como perdida)
    input_rect = pygame.Rect((WIDTH - 380) // 2, HEIGHT - ui.TASKBAR_H - 66, 380, 60)
    floor_y = input_rect.top - 4

    while True:
        frame_start = pygame.time.get_ticks()

        # Verifica o tempo da música para aumentar a velocidade das palavras
        if not accelerated_speed and pygame.mixer.music.get_busy() and \
                pygame.mixer.music.get_pos() >= MUSIC_ACCELERATION_TIME_MS:
            print("Acelerando a velocidade das palavras!")
            current_min_speed *= 2  # Dobra a velocidade mínima
            current_max_speed *= 2  # Dobra a velocidade máxima
            accelerated_speed = True  # Garante que só acelere uma vez

        for event in pygame.event.get():
            if ui.process_system_event(event):
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    action = pause_menu()
                    if action == "restart":
                        return "restart"
                    elif action == "menu":
                        return "menu"
                    backspace_held = False
                elif event.key == pygame.K_BACKSPACE:
                    if input_text:  # Apaga um caractere imediatamente ao primeiro toque
                        input_text = input_text[:-1]
                    backspace_held = True
                    backspace_timer = 0  # Reseta o timer ao pressionar
                elif event.key == pygame.K_RETURN:
                    matched = False
                    input_lower = input_text.lower()
                    for i, word in enumerate(falling_words):
                        if input_lower == word["word"]:
                            special_bonus = BONUS_MODE_COMBO_ADDITION if word.get("special") else 0
                            base_multiplier = min(combo + 1, COMBO_MAX_MULTIPLIER_BASE)
                            total_multiplier = base_multiplier + special_bonus

                            points = (SPECIAL_WORD_BONUS_SCORE if word.get("special") else BASE_SCORE_PER_WORD)
                            score += points * total_multiplier

                            bar_value = min(bar_value + ENERGY_GAIN_ON_CORRECT, MAX_ENERGY)
                            falling_words.pop(i)
                            combo += 1
                            matched = True
                            break
                    if not matched:
                        bar_value = max(bar_value - ENERGY_LOSS_ON_INCORRECT, MIN_ENERGY_FOR_GAME_OVER)
                        combo = 0
                        sfx.play("error")
                        spawn_error_popup(error_popups, t("err_wrong"), floor_y)
                    input_text = ""
                else:
                    if event.unicode:
                        if unicodedata.combining(event.unicode):
                            continue
                        if event.unicode == "~":  # Evita bug do til
                            continue
                        if event.unicode.isprintable():
                            input_text += event.unicode
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if click_error_popups(error_popups, event.pos):
                    play_button_click_sound()
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_BACKSPACE:
                    backspace_held = False
            elif event.type == NEW_WORD_EVENT:
                falling_words.append(new_word(word_list, current_min_speed, current_max_speed))

        # Lógica para backspace contínuo
        if backspace_held and input_text:
            backspace_timer += clock.get_time()
            if backspace_timer >= initial_backspace_delay:
                if backspace_timer - initial_backspace_delay >= repeat_backspace_interval:
                    input_text = input_text[:-1]
                    backspace_timer = initial_backspace_delay
            if not input_text:
                backspace_held = False

        # Atualiza posição e checa palavras que chegaram no chão
        words_to_remove = []
        for word in falling_words:
            word["y"] += word["speed"]
            if word["y"] + word["h"] >= floor_y:
                words_to_remove.append(word)
                bar_value = max(bar_value - ENERGY_LOSS_ON_MISS, MIN_ENERGY_FOR_GAME_OVER)
                combo = 0
                input_text = ""
        for word in words_to_remove:
            falling_words.remove(word)
        if words_to_remove:
            sfx.play("error")
            spawn_error_popup(error_popups, t("err_missed"), floor_y)

        bonus_mode = bar_value >= MAX_ENERGY

        # Energia baixa: as janelinhas de erro se multiplicam (quanto menos energia, mais rápido)
        if LOW_ENERGY_POPUPS:
            low = MAX_ENERGY * LOW_ENERGY_THRESHOLD
            if MIN_ENERGY_FOR_GAME_OVER < bar_value <= low:
                now_t = pygame.time.get_ticks()
                interval = max(450, int(2200 * bar_value / low))
                if now_t - last_low_spawn >= interval:
                    last_low_spawn = now_t
                    spawn_error_popup(error_popups, random.choice(t("low_energy_msgs")), floor_y, sticky=True)
                    sfx.play("error")
            elif bar_value > low and any(p["sticky"] for p in error_popups):
                error_popups[:] = [p for p in error_popups if not p["sticky"]]  # recuperou: limpa tudo

        # ---------------------------- desenho ----------------------------
        ui.draw_desktop(screen)

        typed = input_text.lower()
        for word in falling_words:
            draw_word(word, typed)

        draw_error_popups(error_popups)
        draw_hud(score, bar_value, bonus_mode, combo)

        parts = ui.draw_window(screen, input_rect, t("input_title"), icon="app", controls=("close",))
        ui.draw_textfield(screen, parts.client.inflate(-12, -10), input_text, ui.get_font(16))

        ui.draw_taskbar(screen, tasks=[(t("taskbar_game", n=fase_atual), True)])

        # ------------------------- fim de jogo ---------------------------
        if bar_value <= MIN_ENERGY_FOR_GAME_OVER:
            _save_progress(score)
            pygame.mixer.music.stop()  # Para a música ao finalizar o jogo
            sfx.play("critical")
            if BSOD_ON_GAME_OVER:
                ui.bsod(screen, clock, t("bsod_title"), t("bsod_lines", score=score), t("bsod_continue"))
                ui.draw_desktop(screen)  # volta ao desktop para o diálogo de game over
                ui.draw_taskbar(screen, tasks=[(t("taskbar_game", n=fase_atual), True)])
            return draw_game_over(score)

        pygame.display.flip()

        # FPS adaptativo baseado no hardware e performance
        frame_time = pygame.time.get_ticks() - frame_start
        performance_monitor.update(frame_time)
        clock.tick(target_fps)

        if not pygame.mixer.music.get_busy():
            # Música acabou: espera ~1 segundo e mostra "Fase concluída"
            for _ in range(60):
                clock.tick(60)
            _save_progress(score)
            pygame.mixer.music.stop()
            sfx.play("tada")
            return draw_fase_concluida(score)


# ==========================================================================
# Menu principal (a "área de trabalho")
# ==========================================================================
# Posição das janelas do menu (lembrada enquanto o jogo estiver aberto)
_window_rects = {}
MENU_CONTROLS = ("min", "close")


def draw_main_menu():
    big = ui.get_font(44, True)
    font = ui.get_font(13)

    win_w, win_h = 420, 300
    win_rect = _window_rects.setdefault(
        "main", pygame.Rect((WIDTH - win_w) // 2, (HEIGHT - ui.TASKBAR_H - win_h) // 2, win_w, win_h))
    parts = ui.window_parts(win_rect, MENU_CONTROLS)
    c = parts.client

    play_btn = ui.Button((c.centerx - 80, c.y + 118, 160, 28), t("play"), default=True)
    lang_btn = ui.Button((c.centerx - 80, c.y + 154, 160, 28), t("language"))
    exit_btn = ui.Button((c.centerx - 80, c.y + 190, 160, 28), t("exit"))
    drag = ui.WindowDrag(win_rect, MENU_CONTROLS, [play_btn.rect, lang_btn.rect, exit_btn.rect])
    window_state = "open"   # "open", "minimized" (só na barra de tarefas) ou "closed"

    icon_defs = [("my_computer", "computer"), ("app", "app"), ("recycle_bin", "trash")]
    icon_rects = [pygame.Rect(10, 10 + i * (ui.ICON_H + 10), ui.ICON_W, ui.ICON_H) for i in range(len(icon_defs))]
    selected = None
    last_click = (None, 0)
    start_open = False

    def shut_down():
        choice = ui.message_box(
            screen, clock, t("shutdown_title"),
            [t("shutdown_ask")],
            icon="warning", buttons=[t("yes"), t("no")], default=1, cancel=1,
            on_click=play_button_click_sound,
        )
        if choice == 0:
            pygame.quit()
            sys.exit()

    def about():
        ui.message_box(screen, clock, t("about_title"),
                       ["Typing Hero 98", "© 2024 paulo augusto"],
                       icon="info", buttons=[t("ok")], cancel=0, on_click=play_button_click_sound)

    def icon_label(key):
        return "Typing Hero" if key == "app" else t(key)

    while True:
        # textos dependem do idioma atual
        play_btn.text, lang_btn.text, exit_btn.text = t("play"), t("language"), t("exit")
        start_menu = ui.StartMenu([("play", t("play"), "app"), ("language", t("language"), "computer"),
                                   ("about", t("about"), "info"), None, ("shutdown", t("shutdown"), "computer")],
                                  banner_text=t("start_banner"))

        parts = ui.window_parts(win_rect, MENU_CONTROLS)
        c = parts.client
        window_open = window_state == "open"
        tasks = [] if window_state == "closed" else [("Typing Hero", window_open)]

        # ---------------------------- desenho ----------------------------
        ui.draw_desktop(screen)
        for i, (key, kind) in enumerate(icon_defs):
            ui.draw_desktop_icon(screen, icon_rects[i], icon_label(key), kind, selected == i)

        if window_open:
            ui.draw_window(screen, win_rect, "Typing Hero", icon="app", controls=MENU_CONTROLS)
            ui.draw_text(screen, "TYPING HERO", big, ui.SHADOW, (c.centerx + 2, c.y + 46), anchor="center")
            ui.draw_text(screen, "TYPING HERO", big, ui.NAVY, (c.centerx, c.y + 44), anchor="center")
            ui.draw_text(screen, t("tagline"), font, ui.BLACK, (c.centerx, c.y + 88), anchor="center")
            play_btn.draw(screen, font)
            lang_btn.draw(screen, font)
            exit_btn.draw(screen, font)
            ui.draw_status_panel(screen, (c.x + 4, c.bottom - 24, c.w - 8, 20), "© 2024 paulo augusto")

        ui.draw_taskbar(screen, tasks=tasks, start_pressed=start_open)
        if start_open:
            start_menu.draw(screen)
        pygame.display.flip()

        # ---------------------------- eventos ----------------------------
        for event in pygame.event.get():
            if ui.process_system_event(event):
                continue
            if window_open and not start_open and drag.handle(event):
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    start_open = False
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and window_open:
                    play_button_click_sound()
                    return "levels"
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Botões da barra de título: _ minimiza, X fecha
                if window_open and not start_open:
                    if parts.close.collidepoint(event.pos):
                        play_button_click_sound()
                        window_state = "closed"
                        continue
                    if parts.minimize.collidepoint(event.pos):
                        play_button_click_sound()
                        window_state = "minimized"
                        continue
                # Botão da janela na barra de tarefas: alterna entre minimizada e aberta
                if tasks and ui.task_button_rect(0).collidepoint(event.pos):
                    start_open = False
                    window_state = "minimized" if window_open else "open"
                    continue
                if ui.lang_tray_rect().collidepoint(event.pos):
                    start_open = False
                    play_button_click_sound()
                    language_dialog()
                    continue
                if ui.start_button_rect().collidepoint(event.pos):
                    start_open = not start_open
                    continue
                if start_open:
                    choice = start_menu.hit(event.pos)
                    start_open = False
                    if choice == "play":
                        play_button_click_sound()
                        return "levels"
                    if choice == "language":
                        play_button_click_sound()
                        language_dialog()
                    if choice == "about":
                        play_button_click_sound()
                        about()
                    if choice == "shutdown":
                        play_button_click_sound()
                        shut_down()
                    continue

                # Ícones do desktop: clique seleciona, duplo clique abre
                # (a janela aberta fica por cima dos ícones)
                on_window = window_open and win_rect.collidepoint(event.pos)
                hit = None if on_window else next(
                    (i for i, r in enumerate(icon_rects) if r.collidepoint(event.pos)), None)
                now = pygame.time.get_ticks()
                if hit is not None:
                    if last_click[0] == hit and now - last_click[1] < 450:
                        play_button_click_sound()
                        key = icon_defs[hit][0]
                        if key == "app":
                            if not window_open:      # janela fechada/minimizada: reabre
                                window_state = "open"
                                last_click = (None, 0)
                                selected = hit
                                continue
                            return "levels"
                        if key == "my_computer":
                            ui.message_box(screen, clock, t("sysprops_title"),
                                           ["Typing Hero 98", t("sysprops_text")],
                                           icon="info", buttons=[t("ok")], cancel=0)
                        else:
                            ui.message_box(screen, clock, t("recycle_bin"),
                                           [t("bin_empty")],
                                           icon="info", buttons=[t("ok")], cancel=0)
                        last_click = (None, 0)
                    else:
                        last_click = (hit, now)
                    selected = hit
                elif not on_window:
                    selected = None

            if not window_open:
                continue
            if play_btn.handle(event):
                play_button_click_sound()
                return "levels"
            if lang_btn.handle(event):
                play_button_click_sound()
                language_dialog()
            if exit_btn.handle(event):
                play_button_click_sound()
                shut_down()

        clock.tick(60)


# ==========================================================================
# Seleção de fases (lista estilo Windows Explorer)
# ==========================================================================
def draw_level_selection_menu():
    global fase_atual

    font = ui.get_font(13)
    bold = ui.get_font(13, True)

    total = len(fases)
    row_h = 20
    head_h = 20
    list_h = head_h + total * row_h + 4
    client_h = 30 + list_h + 16 + 24 + 12
    win_w = 560
    win_h = client_h + 3 + 18 + 2 + 3
    controls = ("close",)
    win_rect = _window_rects.setdefault(
        "levels", pygame.Rect((WIDTH - win_w) // 2, max(4, (HEIGHT - ui.TASKBAR_H - win_h) // 2), win_w, win_h))
    parts = ui.window_parts(win_rect, controls)
    c = parts.client

    play_btn = ui.Button((c.right - 10 - 90 * 2 - 8, c.bottom - 12 - 24, 90, 24), t("play"), default=True)
    back_btn = ui.Button((c.right - 10 - 90, c.bottom - 12 - 24, 90, 24), t("back"))
    drag = ui.WindowDrag(win_rect, controls, [play_btn.rect, back_btn.rect])

    selected = max(unlocked_fases) if unlocked_fases else 1
    selected = min(selected, total)
    last_click = (None, 0)

    def row_rect(i):  # i começa em 1
        return pygame.Rect(list_rect.x + 2, list_rect.y + 2 + head_h + (i - 1) * row_h, list_rect.w - 4, row_h)

    def start_level(i):
        global fase_atual
        play_button_click_sound()
        fase_atual = i
        return "game"

    while True:
        # Layout recalculado a cada quadro (a janela pode ter sido arrastada)
        parts = ui.window_parts(win_rect, controls)
        c = parts.client
        list_rect = pygame.Rect(c.x + 10, c.y + 30, c.w - 20, list_h)
        col_fase = list_rect.x + 2
        col_score = list_rect.x + 220
        col_status = list_rect.x + 380
        col_end = list_rect.right - 2

        play_btn.enabled = selected in unlocked_fases
        scores = lang_scores()  # recordes do idioma atual

        # ---------------------------- desenho ----------------------------
        ui.draw_desktop(screen)
        play_btn.text, back_btn.text = t("play"), t("back")
        ui.draw_window(screen, win_rect, t("level_select_title"), icon="folder", controls=controls)
        ui.draw_text(screen, t("level_select_prompt"), font, ui.BLACK, (c.x + 10, c.y + 9))

        pygame.draw.rect(screen, ui.WHITE, list_rect)
        ui.bevel(screen, list_rect, False)

        # Cabeçalho das colunas
        record_label = f"{t('col_record')} ({get_language().upper()})"
        for x0, x1, label in ((col_fase, col_score, t("col_level")), (col_score, col_status, record_label), (col_status, col_end, t("col_status"))):
            hr = pygame.Rect(x0, list_rect.y + 2, x1 - x0, head_h)
            pygame.draw.rect(screen, ui.FACE, hr)
            ui.bevel_thin(screen, hr, True)
            ui.draw_text(screen, label, font, ui.BLACK, (hr.x + 6, hr.centery - font.get_height() // 2))

        for i in range(1, total + 1):
            rr = row_rect(i)
            unlocked = i in unlocked_fases
            sel = (i == selected)
            if sel:
                pygame.draw.rect(screen, ui.NAVY, rr.inflate(-2, 0))
            fg = ui.WHITE if sel else (ui.BLACK if unlocked else ui.SHADOW)
            ty = rr.centery - font.get_height() // 2

            ui.draw_icon(screen, "folder", (col_fase + 4, rr.centery - 8), 16)
            ui.draw_text(screen, t("level_n", n=i), font, fg, (col_fase + 26, ty))
            score_txt = str(scores[str(i)]) if str(i) in scores else "-"
            ui.draw_text(screen, score_txt, font, fg, (col_score + 6, ty))
            ui.draw_text(screen, t("unlocked") if unlocked else t("locked"), font, fg, (col_status + 6, ty))
            if sel:
                ui.dotted_rect(screen, rr.inflate(-2, 0), ui.WHITE)

        play_btn.draw(screen, font)
        back_btn.draw(screen, font)

        ui.draw_taskbar(screen, tasks=[(t("level_select_title"), True)])
        pygame.display.flip()

        # ---------------------------- eventos ----------------------------
        for event in pygame.event.get():
            if ui.process_system_event(event) or drag.handle(event):
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    play_button_click_sound()
                    return "menu"
                elif event.key == pygame.K_UP:
                    selected = max(1, selected - 1)
                elif event.key == pygame.K_DOWN:
                    selected = min(total, selected + 1)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and selected in unlocked_fases:
                    return start_level(selected)
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if parts.close.collidepoint(event.pos):   # X da janela: volta ao menu
                    play_button_click_sound()
                    return "menu"
                if ui.lang_tray_rect().collidepoint(event.pos):
                    play_button_click_sound()
                    language_dialog()
                    continue
                for i in range(1, total + 1):
                    if row_rect(i).collidepoint(event.pos):
                        now = pygame.time.get_ticks()
                        if last_click[0] == i and now - last_click[1] < 450 and i in unlocked_fases:
                            return start_level(i)
                        last_click = (i, now)
                        selected = i
                        break

            if play_btn.handle(event):
                return start_level(selected)
            if back_btn.handle(event):
                play_button_click_sound()
                return "menu"

        clock.tick(60)


# ==========================================================================
# Máquina de estados
# ==========================================================================
def run_game():
    current_state = "menu"

    if SHOW_BOOT_SCREEN:
        ui.boot_screen(screen, clock)
        sfx.play("startup")

    while True:
        if current_state == "menu":
            if not pygame.mixer.music.get_busy():
                play_menu_music()
            current_state = draw_main_menu()
        elif current_state == "game":
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            returned_state = main_game()
            if returned_state == "menu":
                current_state = "menu"
            elif returned_state == "restart":
                current_state = "game"
            else:
                current_state = returned_state
        elif current_state == "levels":
            current_state = draw_level_selection_menu()
        elif current_state == "restart":
            current_state = "game"
        else:
            pygame.quit()
            sys.exit()


if __name__ == "__main__":
    run_game()
