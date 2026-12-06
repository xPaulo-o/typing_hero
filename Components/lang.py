"""
lang.py - Idiomas do jogo (Português, English, Español).

Uso:
    from lang import t, set_language
    t("play")                       -> "Jogar" / "Play" / "Jugar"
    t("score_line", score=10)       -> "Pontos: 10" ...
O idioma escolhido é salvo no save_data.json (chave "language").
"""

LANGUAGES = [("pt", "Português"), ("en", "English"), ("es", "Español")]
DEFAULT = "pt"
_current = DEFAULT

# Cada entrada: chave -> {idioma: texto}
S = {
    # ---- geral / menu ----
    "play": {"pt": "Jogar", "en": "Play", "es": "Jugar"},
    "exit": {"pt": "Sair", "en": "Exit", "es": "Salir"},
    "back": {"pt": "Voltar", "en": "Back", "es": "Volver"},
    "ok": {"pt": "OK", "en": "OK", "es": "Aceptar"},
    "cancel": {"pt": "Cancelar", "en": "Cancel", "es": "Cancelar"},
    "yes": {"pt": "Sim", "en": "Yes", "es": "Sí"},
    "no": {"pt": "Não", "en": "No", "es": "No"},
    "language": {"pt": "Idioma...", "en": "Language...", "es": "Idioma..."},
    "language_title": {"pt": "Idioma", "en": "Language", "es": "Idioma"},
    "language_prompt": {"pt": "Escolha o idioma do jogo:", "en": "Choose the game language:", "es": "Elige el idioma del juego:"},
    "tagline": {"pt": "Digite as palavras antes que elas caiam!", "en": "Type the words before they fall!",
                "es": "¡Escribe las palabras antes de que caigan!"},
    "about": {"pt": "Sobre...", "en": "About...", "es": "Acerca de..."},
    "about_title": {"pt": "Sobre o Typing Hero", "en": "About Typing Hero", "es": "Acerca de Typing Hero"},
    "shutdown": {"pt": "Desligar...", "en": "Shut Down...", "es": "Apagar..."},
    "shutdown_title": {"pt": "Desligar o Windows", "en": "Shut Down Windows", "es": "Apagar Windows"},
    "shutdown_ask": {"pt": "Tem certeza de que deseja encerrar o Typing Hero?",
                     "en": "Are you sure you want to close Typing Hero?",
                     "es": "¿Seguro que quieres cerrar Typing Hero?"},
    "my_computer": {"pt": "Meu Computador", "en": "My Computer", "es": "Mi PC"},
    "recycle_bin": {"pt": "Lixeira", "en": "Recycle Bin", "es": "Papelera"},
    "sysprops_title": {"pt": "Propriedades do Sistema", "en": "System Properties", "es": "Propiedades del sistema"},
    "sysprops_text": {"pt": "Rodando em Python + Pygame", "en": "Running on Python + Pygame",
                      "es": "Ejecutándose en Python + Pygame"},
    "bin_empty": {"pt": "A Lixeira está vazia.", "en": "The Recycle Bin is empty.", "es": "La Papelera está vacía."},
    "start": {"pt": "Iniciar", "en": "Start", "es": "Inicio"},
    "start_banner": {"pt": "Typing Hero", "en": "Typing Hero", "es": "Typing Hero"},

    # ---- seleção de fase ----
    "level_select_title": {"pt": "Selecionar fase", "en": "Select level", "es": "Seleccionar nivel"},
    "level_select_prompt": {"pt": "Escolha uma fase para jogar:", "en": "Choose a level to play:",
                            "es": "Elige un nivel para jugar:"},
    "col_level": {"pt": "Fase", "en": "Level", "es": "Nivel"},
    "col_record": {"pt": "Recorde", "en": "High score", "es": "Récord"},
    "col_status": {"pt": "Situação", "en": "Status", "es": "Estado"},
    "unlocked": {"pt": "Liberada", "en": "Unlocked", "es": "Desbloqueado"},
    "locked": {"pt": "Bloqueada", "en": "Locked", "es": "Bloqueado"},
    "level_n": {"pt": "Fase {n}", "en": "Level {n}", "es": "Nivel {n}"},
    "taskbar_game": {"pt": "Typing Hero - Fase {n}", "en": "Typing Hero - Level {n}", "es": "Typing Hero - Nivel {n}"},

    # ---- gameplay ----
    "scoreboard": {"pt": "Placar", "en": "Score", "es": "Marcador"},
    "points": {"pt": "Pontos: {score}", "en": "Points: {score}", "es": "Puntos: {score}"},
    "energy": {"pt": "Energia", "en": "Energy", "es": "Energía"},
    "combo": {"pt": "Combo x{mult}", "en": "Combo x{mult}", "es": "Combo x{mult}"},
    "combo_none": {"pt": "Combo: -", "en": "Combo: -", "es": "Combo: -"},
    "bonus_mode": {"pt": "MODO BÔNUS!", "en": "BONUS MODE!", "es": "¡MODO BONO!"},
    "bonus_title": {"pt": "BÔNUS!", "en": "BONUS!", "es": "¡BONO!"},
    "input_title": {"pt": "Digite a palavra e aperte Enter", "en": "Type the word and press Enter",
                    "es": "Escribe la palabra y pulsa Enter"},
    "word_titles": {"pt": ["Aviso", "Mensagem", "Sistema", "Erro", "Atenção", "Aplicativo", "Palavra.exe"],
                    "en": ["Warning", "Message", "System", "Error", "Attention", "Application", "Word.exe"],
                    "es": ["Aviso", "Mensaje", "Sistema", "Error", "Atención", "Aplicación", "Palabra.exe"]},
    "error_titles": {"pt": ["Erro", "Aviso do sistema", "Operação ilegal", "Erro de aplicativo"],
                     "en": ["Error", "System warning", "Illegal operation", "Application error"],
                     "es": ["Error", "Aviso del sistema", "Operación ilegal", "Error de aplicación"]},
    "err_wrong": {"pt": "Palavra incorreta!", "en": "Incorrect word!", "es": "¡Palabra incorrecta!"},
    "err_missed": {"pt": "Falha ao digitar a tempo.", "en": "Failed to type in time.", "es": "No escribiste a tiempo."},
    "low_energy_msgs": {
        "pt": ["Energia crítica!", "Memória insuficiente.", "O sistema vai travar!", "Vírus detectado!",
               "Erro de proteção geral.", "Arquivo corrompido.", "Digite mais rápido!", "Nenhuma resposta."],
        "en": ["Critical energy!", "Out of memory.", "The system will crash!", "Virus detected!",
               "General protection fault.", "File corrupted.", "Type faster!", "Not responding."],
        "es": ["¡Energía crítica!", "Memoria insuficiente.", "¡El sistema se bloqueará!", "¡Virus detectado!",
               "Error de protección general.", "Archivo dañado.", "¡Escribe más rápido!", "No responde."],
    },

    # ---- diálogos ----
    "gameover_title": {"pt": "Typing Hero - Erro fatal", "en": "Typing Hero - Fatal error",
                       "es": "Typing Hero - Error grave"},
    "final_score": {"pt": "Pontuação final: {score}", "en": "Final score: {score}", "es": "Puntuación final: {score}"},
    "energy_zero": {"pt": "A energia do sistema chegou a zero.", "en": "System energy has reached zero.",
                    "es": "La energía del sistema llegó a cero."},
    "restart_level": {"pt": "Reiniciar fase", "en": "Restart level", "es": "Reiniciar nivel"},
    "main_menu": {"pt": "Menu principal", "en": "Main menu", "es": "Menú principal"},
    "paused_title": {"pt": "Pausado", "en": "Paused", "es": "Pausado"},
    "paused_text": {"pt": "O jogo está pausado.", "en": "The game is paused.", "es": "El juego está en pausa."},
    "paused_ask": {"pt": "O que você deseja fazer?", "en": "What would you like to do?", "es": "¿Qué quieres hacer?"},
    "resume": {"pt": "Retomar", "en": "Resume", "es": "Reanudar"},
    "done_title": {"pt": "Fase concluída", "en": "Level complete", "es": "Nivel completado"},
    "done_text": {"pt": "Fase concluída!", "en": "Level complete!", "es": "¡Nivel completado!"},
    "score_line": {"pt": "Pontuação: {score}", "en": "Score: {score}", "es": "Puntuación: {score}"},
    "select_level": {"pt": "Selecionar fase", "en": "Select level", "es": "Seleccionar nivel"},

    # ---- tela azul (BSOD) ----
    "bsod_title": {"pt": " Typing Hero ", "en": " Typing Hero ", "es": " Typing Hero "},
    "bsod_lines": {
        "pt": ["Ocorreu uma exceção fatal 0E em 0028:C0011E36 no VxD ENERGIA(01).",
               "A aplicação atual será encerrada.",
               "",
               "*  Pressione qualquer tecla para encerrar a aplicação atual.",
               "*  Pressione Ctrl+Alt+Del para reiniciar o computador. Você",
               "   perderá todas as informações não salvas em todos os aplicativos.",
               "",
               "Pontuação final: {score}"],
        "en": ["A fatal exception 0E has occurred at 0028:C0011E36 in VXD ENERGY(01).",
               "The current application will be terminated.",
               "",
               "*  Press any key to terminate the current application.",
               "*  Press CTRL+ALT+DEL again to restart your computer. You will",
               "   lose any unsaved information in all applications.",
               "",
               "Final score: {score}"],
        "es": ["Se ha producido una excepción fatal 0E en 0028:C0011E36 en VxD ENERGIA(01).",
               "La aplicación actual se cerrará.",
               "",
               "*  Pulsa cualquier tecla para cerrar la aplicación actual.",
               "*  Pulsa Ctrl+Alt+Supr para reiniciar el equipo. Perderás",
               "   toda la información no guardada en todas las aplicaciones.",
               "",
               "Puntuación final: {score}"],
    },
    "bsod_continue": {"pt": "Pressione qualquer tecla para continuar _", "en": "Press any key to continue _",
                      "es": "Pulsa cualquier tecla para continuar _"},

    # ---- boot ----
    "boot_bios": {
        "pt": ["Typing Hero BIOS v1.0", "Memória: 640K ................ OK", "Teclado ...................... OK",
               "Carregando Typing Hero 95..."],
        "en": ["Typing Hero BIOS v1.0", "Memory: 640K ................. OK", "Keyboard ..................... OK",
               "Loading Typing Hero 95..."],
        "es": ["Typing Hero BIOS v1.0", "Memoria: 640K ............... OK", "Teclado ...................... OK",
               "Cargando Typing Hero 95..."],
    },
    "boot_edition": {"pt": "Edição Windows 95", "en": "Windows 95 Edition", "es": "Edición Windows 95"},
    "boot_starting": {"pt": "Iniciando o Windows...", "en": "Starting Windows...", "es": "Iniciando Windows..."},
}


def set_language(code):
    global _current
    if code in dict(LANGUAGES):
        _current = code


def get_language():
    return _current


def t(key, **fmt):
    entry = S[key].get(_current) or S[key][DEFAULT]
    if isinstance(entry, str) and fmt:
        return entry.format(**fmt)
    if isinstance(entry, list) and fmt:
        return [e.format(**fmt) for e in entry]
    return entry
