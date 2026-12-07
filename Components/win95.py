"""
win95.py - Mini-kit visual estilo Windows 98 para Pygame
(o nome do arquivo ficou win95 para não quebrar imports e o build).

Tudo é desenhado por código (retângulos, linhas e polígonos), sem imagens.
O jogo inteiro é desenhado numa resolução lógica pequena (960x540) e o
Pygame escala para a tela com pixels "quadradões" (flag pygame.SCALED).

Fonte: por padrão tenta "Microsoft Sans Serif" / Tahoma do sistema.
Para um visual 100% fiel, coloque uma fonte pixelada .ttf em
    fonts/win95.ttf
na raiz do projeto e ela será usada automaticamente.
"""

import os
import sys
import time

import pygame

from lang import t, get_language

# --------------------------------------------------------------------------
# Resolução lógica e medidas
# --------------------------------------------------------------------------
LOGICAL_W, LOGICAL_H = 960, 540
TASKBAR_H = 28

if getattr(sys, "frozen", False):
    _PROJECT_DIR = sys._MEIPASS
else:
    _PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------
# Paleta clássica
# --------------------------------------------------------------------------
FACE = (192, 192, 192)
LIGHT = (223, 223, 223)
SHADOW = (128, 128, 128)
DKSHADOW = (0, 0, 0)
HILITE = (255, 255, 255)
NAVY = (0, 0, 128)
INACTIVE = (128, 128, 128)
TEAL = (0, 128, 128)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (160, 0, 0)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
GOLD = (255, 215, 0)
BLUE = (0, 0, 255)

# --------------------------------------------------------------------------
# Fontes e texto
# --------------------------------------------------------------------------
# Tahoma tem desenho mais limpo que a Microsoft Sans Serif em tamanhos pequenos.
_FONT_NAMES = "tahoma,microsoftsansserif,segoeui,dejavusans,liberationsans,arial"
# True = letras suavizadas (mais nítidas e fáceis de ler). False = serrilhado 100% retrô.
TEXT_ANTIALIAS = True
_fonts = {}
_text_cache = {}


def get_font(size=13, bold=False):
    key = (size, bold)
    font = _fonts.get(key)
    if font is None:
        path = os.path.join(_PROJECT_DIR, "fonts", "win95.ttf")
        if os.path.isfile(path):
            font = pygame.font.Font(path, size)
            font.set_bold(bold)
        else:
            font = pygame.font.SysFont(_FONT_NAMES, size, bold=bold)
        _fonts[key] = font
    return font


_MONO_NAMES = "couriernew,consolas,dejavusansmono,liberationmono,monospace"


def get_mono(size=14):
    key = ("mono", size)
    font = _fonts.get(key)
    if font is None:
        font = pygame.font.SysFont(_MONO_NAMES, size)
        _fonts[key] = font
    return font


def text_surf(text, font, color):
    """Texto renderizado (suavizado conforme TEXT_ANTIALIAS), com cache."""
    key = (text, id(font), color)
    surf = _text_cache.get(key)
    if surf is None:
        if len(_text_cache) > 800:
            _text_cache.clear()
        surf = font.render(text, TEXT_ANTIALIAS, color)
        _text_cache[key] = surf
    return surf


def draw_text(surface, text, font, color, pos, anchor="topleft", shadow=None):
    if not text:
        return pygame.Rect(pos, (0, 0))
    surf = text_surf(text, font, color)
    rect = surf.get_rect(**{anchor: pos})
    if shadow is not None:
        surface.blit(text_surf(text, font, shadow), rect.move(1, 1))
    surface.blit(surf, rect)
    return rect


def fit_text(text, font, max_w):
    """Corta o texto com '...' se não couber em max_w."""
    if font.size(text)[0] <= max_w:
        return text
    while text and font.size(text + "...")[0] > max_w:
        text = text[:-1]
    return text + "..."


# --------------------------------------------------------------------------
# Bordas em relevo
# --------------------------------------------------------------------------
def bevel(surface, rect, raised=True):
    """Borda 3D de 2px (a clássica dos botões e janelas do Win95)."""
    r = pygame.Rect(rect)
    if raised:
        o_tl, o_br, i_tl, i_br = HILITE, DKSHADOW, LIGHT, SHADOW
    else:
        o_tl, o_br, i_tl, i_br = SHADOW, HILITE, DKSHADOW, LIGHT
    _edges(surface, r, o_tl, o_br)
    _edges(surface, r.inflate(-2, -2), i_tl, i_br)


def bevel_thin(surface, rect, raised=True):
    """Borda 3D de 1px (barras de status, bandeja, etc.)."""
    r = pygame.Rect(rect)
    if raised:
        _edges(surface, r, HILITE, SHADOW)
    else:
        _edges(surface, r, SHADOW, HILITE)


def _edges(surface, r, tl, br):
    pygame.draw.line(surface, tl, (r.left, r.top), (r.right - 1, r.top))
    pygame.draw.line(surface, tl, (r.left, r.top), (r.left, r.bottom - 1))
    pygame.draw.line(surface, br, (r.left, r.bottom - 1), (r.right - 1, r.bottom - 1))
    pygame.draw.line(surface, br, (r.right - 1, r.top), (r.right - 1, r.bottom - 1))


def dotted_rect(surface, rect, color=BLACK):
    r = pygame.Rect(rect)
    for x in range(r.left, r.right, 2):
        surface.set_at((x, r.top), color)
        surface.set_at((x, r.bottom - 1), color)
    for y in range(r.top, r.bottom, 2):
        surface.set_at((r.left, y), color)
        surface.set_at((r.right - 1, y), color)


# --------------------------------------------------------------------------
# Ícones desenhados por código (32x32)
# --------------------------------------------------------------------------
_icon_cache = {}


def get_icon(kind, size=32):
    key = (kind, size)
    icon = _icon_cache.get(key)
    if icon is None:
        icon = _make_icon(kind)
        if size != 32:
            icon = pygame.transform.scale(icon, (size, size))
        _icon_cache[key] = icon
    return icon


def draw_icon(surface, kind, pos, size=32):
    surface.blit(get_icon(kind, size), pos)


def _make_icon(kind):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    if kind == "computer":
        pygame.draw.rect(s, FACE, (3, 2, 26, 20))
        bevel(s, (3, 2, 26, 20), True)
        pygame.draw.rect(s, SHADOW, (7, 5, 18, 13))
        pygame.draw.rect(s, TEAL, (8, 6, 16, 11))
        pygame.draw.rect(s, FACE, (11, 22, 10, 3))
        pygame.draw.rect(s, BLACK, (11, 22, 10, 3), 1)
        pygame.draw.rect(s, FACE, (5, 25, 22, 5))
        pygame.draw.rect(s, BLACK, (5, 25, 22, 5), 1)
    elif kind == "folder":
        pygame.draw.rect(s, YELLOW, (2, 6, 12, 5))
        pygame.draw.rect(s, BLACK, (2, 6, 12, 5), 1)
        pygame.draw.rect(s, YELLOW, (2, 10, 28, 18))
        pygame.draw.rect(s, BLACK, (2, 10, 28, 18), 1)
        pygame.draw.line(s, WHITE, (3, 11), (28, 11))
        pygame.draw.line(s, (192, 192, 0), (3, 27), (29, 27))
    elif kind == "trash":
        pygame.draw.polygon(s, FACE, [(8, 9), (24, 9), (22, 29), (10, 29)])
        pygame.draw.polygon(s, BLACK, [(8, 9), (24, 9), (22, 29), (10, 29)], 1)
        pygame.draw.rect(s, FACE, (6, 6, 20, 3))
        pygame.draw.rect(s, BLACK, (6, 6, 20, 3), 1)
        pygame.draw.rect(s, BLACK, (13, 3, 6, 3), 1)
        for x in (13, 16, 19):
            pygame.draw.line(s, SHADOW, (x, 12), (x, 26))
    elif kind == "app":
        pygame.draw.rect(s, FACE, (3, 4, 26, 24))
        pygame.draw.rect(s, BLACK, (3, 4, 26, 24), 1)
        pygame.draw.rect(s, NAVY, (5, 6, 22, 5))
        pygame.draw.rect(s, WHITE, (5, 12, 22, 14))
        pygame.draw.rect(s, SHADOW, (5, 12, 22, 14), 1)
        pygame.draw.line(s, BLACK, (10, 16), (21, 16), 2)
        pygame.draw.line(s, BLACK, (15, 16), (15, 23), 2)
    elif kind == "error":
        pygame.draw.circle(s, RED, (16, 16), 14)
        pygame.draw.circle(s, DARK_RED, (16, 16), 14, 1)
        pygame.draw.line(s, WHITE, (10, 10), (22, 22), 4)
        pygame.draw.line(s, WHITE, (22, 10), (10, 22), 4)
    elif kind == "info":
        pygame.draw.circle(s, WHITE, (16, 16), 14)
        pygame.draw.circle(s, BLUE, (16, 16), 14, 2)
        pygame.draw.circle(s, BLUE, (16, 9), 2)
        pygame.draw.rect(s, BLUE, (14, 13, 4, 11))
    elif kind == "speaker":
        pygame.draw.rect(s, (255, 255, 0), (6, 12, 6, 9))
        pygame.draw.rect(s, BLACK, (6, 12, 6, 9), 2)
        pygame.draw.polygon(s, (255, 255, 0), [(11, 12), (20, 4), (20, 28), (11, 20)])
        pygame.draw.polygon(s, BLACK, [(11, 12), (20, 4), (20, 28), (11, 20)], 2)
        pygame.draw.arc(s, BLACK, (17, 9, 10, 14), -1.1, 1.1, 2)
        pygame.draw.arc(s, BLACK, (18, 4, 13, 24), -1.1, 1.1, 2)
    elif kind == "warning":
        pts = [(16, 3), (30, 28), (2, 28)]
        pygame.draw.polygon(s, YELLOW, pts)
        pygame.draw.polygon(s, BLACK, pts, 2)
        pygame.draw.rect(s, BLACK, (15, 11, 3, 9))
        pygame.draw.rect(s, BLACK, (15, 22, 3, 3))
    return s


# --------------------------------------------------------------------------
# Janelas
# --------------------------------------------------------------------------
class WindowParts:
    """Retângulos úteis de uma janela: área do cliente, barra de título e botões."""

    def __init__(self, client, titlebar, close, minimize, maximize):
        self.client = client
        self.titlebar = titlebar
        self.close = close
        self.minimize = minimize
        self.maximize = maximize


def window_parts(rect, controls=("min", "max", "close"), compact=False):
    r = pygame.Rect(rect)
    bd = 2 if compact else 3
    title_h = 14 if compact else 18
    bw, bh = (12, 10) if compact else (16, 14)

    tb = pygame.Rect(r.x + bd, r.y + bd, r.w - 2 * bd, title_h)
    by = tb.y + (title_h - bh) // 2
    right = tb.right - 2
    close = mini = maxi = None
    if "close" in controls:
        close = pygame.Rect(right - bw, by, bw, bh)
        right = close.left - 2
    if "max" in controls:
        maxi = pygame.Rect(right - bw, by, bw, bh)
        right = maxi.left
    if "min" in controls:
        mini = pygame.Rect(right - bw, by, bw, bh)

    top = tb.bottom + 2
    client = pygame.Rect(r.x + bd, top, r.w - 2 * bd, r.bottom - bd - top)
    return WindowParts(client, tb, close, mini, maxi)


TITLE_ACTIVE = (NAVY, (16, 132, 208))          # degradê da janela ativa (Win98)
TITLE_INACTIVE = (INACTIVE, (192, 192, 192))   # degradê da janela inativa
_gradient_cache = {}


def _lighten(color, k):
    return tuple(int(c + (255 - c) * k) for c in color[:3])


def _hgradient(w, h, c1, c2):
    """Superfície w x h com degradê horizontal de c1 para c2 (com cache)."""
    key = ("h", w, h, c1, c2)
    s = _gradient_cache.get(key)
    if s is None:
        s = pygame.Surface((max(w, 1), max(h, 1)))
        for x in range(w):
            k = x / max(w - 1, 1)
            col = tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))
            pygame.draw.line(s, col, (x, 0), (x, h))
        if len(_gradient_cache) > 200:
            _gradient_cache.clear()
        _gradient_cache[key] = s
    return s


def _vgradient(w, h, top, bottom):
    """Superfície w x h com degradê vertical de `top` para `bottom` (com cache)."""
    key = ("v", w, h, top, bottom)
    s = _gradient_cache.get(key)
    if s is None:
        s = pygame.Surface((max(w, 1), max(h, 1)))
        for y in range(h):
            k = y / max(h - 1, 1)
            col = tuple(int(a + (b - a) * k) for a, b in zip(top, bottom))
            pygame.draw.line(s, col, (0, y), (w, y))
        _gradient_cache[key] = s
    return s


def draw_window(surface, rect, title, active=True, icon=None,
                controls=("min", "max", "close"), compact=False, title_color=None):
    r = pygame.Rect(rect)
    parts = window_parts(r, controls, compact)

    pygame.draw.rect(surface, FACE, r)
    bevel(surface, r, True)

    # Windows 98: barra de título em degradê da esquerda (escura) para a direita (clara)
    if title_color:
        c1, c2 = title_color, _lighten(title_color, 0.55)
    elif active:
        c1, c2 = TITLE_ACTIVE
    else:
        c1, c2 = TITLE_INACTIVE
    surface.blit(_hgradient(parts.titlebar.w, parts.titlebar.h, c1, c2), parts.titlebar)

    font = get_font(11 if compact else 13, True)
    tx = parts.titlebar.x + 3
    if icon:
        isz = 12 if compact else 16
        draw_icon(surface, icon, (tx, parts.titlebar.y + (parts.titlebar.h - isz) // 2), isz)
        tx += isz + 3
    limit = (parts.minimize or parts.maximize or parts.close or parts.titlebar).left - tx - 2
    label = fit_text(title, font, max(limit, 10))
    tsurf = text_surf(label, font, WHITE)
    surface.blit(tsurf, (tx, parts.titlebar.centery - tsurf.get_height() // 2))

    for rect_btn, glyph in ((parts.minimize, "min"), (parts.maximize, "max"), (parts.close, "close")):
        if rect_btn is not None:
            _draw_caption_button(surface, rect_btn, glyph)
    return parts


def _draw_caption_button(surface, rect, glyph):
    pygame.draw.rect(surface, FACE, rect)
    bevel_btn = pygame.Rect(rect)
    # Botões de legenda usam a borda 3D fina de 2 camadas
    _edges(surface, bevel_btn, HILITE, DKSHADOW)
    _edges(surface, bevel_btn.inflate(-2, -2), LIGHT, SHADOW)
    cx, cy = rect.center
    big = rect.w >= 16
    if glyph == "close":
        d = 3 if big else 2
        pygame.draw.line(surface, BLACK, (cx - d, cy - d), (cx + d, cy + d), 2 if big else 1)
        pygame.draw.line(surface, BLACK, (cx - d, cy + d), (cx + d, cy - d), 2 if big else 1)
    elif glyph == "min":
        pygame.draw.rect(surface, BLACK, (cx - 3, cy + 2, 6 if big else 5, 2 if big else 1))
    elif glyph == "max":
        w = 8 if big else 6
        h = 7 if big else 5
        pygame.draw.rect(surface, BLACK, (cx - w // 2, cy - h // 2, w, h), 1)
        pygame.draw.line(surface, BLACK, (cx - w // 2, cy - h // 2 + 1), (cx + w // 2 - 1, cy - h // 2 + 1))


class WindowDrag:
    """
    Deixa uma janela ser arrastada pela barra de título, como no Windows.
    `rect` é o pygame.Rect da janela; ele (e os retângulos em `attached`, como os
    botões dentro da janela) é movido no lugar. handle(event) retorna True quando
    o evento foi usado pelo arrasto.
    """

    def __init__(self, rect, controls=("min", "max", "close"), attached=()):
        self.rect = rect
        self.controls = controls
        self.attached = list(attached)
        self._grab = None

    @property
    def dragging(self):
        return self._grab is not None

    def move_to(self, x, y):
        # Mantém pelo menos um pedaço da barra de título visível acima da barra de tarefas
        x = max(60 - self.rect.w, min(x, LOGICAL_W - 60))
        y = max(0, min(y, LOGICAL_H - TASKBAR_H - 22))
        dx, dy = x - self.rect.x, y - self.rect.y
        if dx or dy:
            self.rect.move_ip(dx, dy)
            for r in self.attached:
                r.move_ip(dx, dy)

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            parts = window_parts(self.rect, self.controls)
            buttons = [b for b in (parts.close, parts.minimize, parts.maximize) if b]
            if parts.titlebar.collidepoint(event.pos) and not any(b.collidepoint(event.pos) for b in buttons):
                self._grab = (event.pos[0] - self.rect.x, event.pos[1] - self.rect.y)
                return True
        elif event.type == pygame.MOUSEMOTION and self._grab is not None:
            self.move_to(event.pos[0] - self._grab[0], event.pos[1] - self._grab[1])
            return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self._grab is not None:
            self._grab = None
            return True
        return False


# --------------------------------------------------------------------------
# Botão
# --------------------------------------------------------------------------
class Button:
    """Botão clássico: afunda ao segurar o mouse e só dispara ao soltar em cima dele."""

    def __init__(self, rect, text, default=False, enabled=True):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.default = default
        self.enabled = enabled
        self._down = False

    def handle(self, event):
        """Retorna True quando o botão foi clicado (soltou o mouse sobre ele)."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._down = self.enabled and self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_down, self._down = self._down, False
            return was_down and self.enabled and self.rect.collidepoint(event.pos)
        return False

    def draw(self, surface, font=None):
        font = font or get_font(13)
        pressed = self._down and self.rect.collidepoint(pygame.mouse.get_pos())
        r = self.rect

        pygame.draw.rect(surface, FACE, r)
        inner = r
        if self.default:
            pygame.draw.rect(surface, BLACK, r, 1)
            inner = r.inflate(-2, -2)
        if pressed:
            pygame.draw.rect(surface, SHADOW, inner, 1)
        else:
            bevel(surface, inner, True)

        off = 1 if pressed else 0
        label = text_surf(self.text, font, BLACK)
        pos = label.get_rect(center=(r.centerx + off, r.centery + off))
        if not self.enabled:
            surface.blit(text_surf(self.text, font, HILITE), pos.move(1, 1))
            surface.blit(text_surf(self.text, font, SHADOW), pos)
        else:
            surface.blit(label, pos)
            if self.default:
                dotted_rect(surface, r.inflate(-8, -8))


# --------------------------------------------------------------------------
# Campos, barras e painéis
# --------------------------------------------------------------------------
def draw_textfield(surface, rect, text, font=None, caret=True):
    font = font or get_font(15)
    r = pygame.Rect(rect)
    pygame.draw.rect(surface, WHITE, r)
    bevel(surface, r, False)

    inner = r.inflate(-8, -4)
    old_clip = surface.get_clip()
    surface.set_clip(inner)

    tw = 0
    x = inner.x
    if text:
        surf = text_surf(text, font, BLACK)
        tw = surf.get_width()
        if tw > inner.w - 3:                      # texto grande: mostra o final
            x = inner.right - tw - 3
        surface.blit(surf, (x, inner.centery - surf.get_height() // 2))
    if caret and (pygame.time.get_ticks() // 500) % 2 == 0:
        cx = x + tw + 1
        pygame.draw.line(surface, BLACK, (cx, inner.y + 1), (cx, inner.bottom - 2))
    surface.set_clip(old_clip)


def draw_progress(surface, rect, value, maximum, color=NAVY):
    """Barra de progresso em blocos, igual à do instalador do Windows."""
    r = pygame.Rect(rect)
    pygame.draw.rect(surface, FACE, r)
    bevel_thin(surface, r, False)
    inner = r.inflate(-6, -6)
    block_w, gap = 9, 2
    total = max(1, inner.w // (block_w + gap))
    filled = int(round(total * max(0, min(value, maximum)) / float(maximum)))
    for i in range(filled):
        pygame.draw.rect(surface, color, (inner.x + i * (block_w + gap), inner.y, block_w, inner.h))


def draw_status_panel(surface, rect, text="", font=None):
    font = font or get_font(12)
    r = pygame.Rect(rect)
    bevel_thin(surface, r, False)
    if text:
        surface.blit(text_surf(text, font, BLACK), (r.x + 4, r.centery - font.get_height() // 2))


# --------------------------------------------------------------------------
# Desktop, ícones e barra de tarefas
# --------------------------------------------------------------------------
ICON_W, ICON_H = 100, 64


def _selected_icon(kind):
    """Ícone com a "película" azul pontilhada que o Win98 usa no ícone selecionado."""
    key = (kind, "selected")
    s = _icon_cache.get(key)
    if s is None:
        s = get_icon(kind).copy()
        for y in range(32):
            for x in range(y % 2, 32, 2):
                if s.get_at((x, y)).a > 0:
                    s.set_at((x, y), NAVY)
        _icon_cache[key] = s
    return s


def draw_desktop_icon(surface, rect, label, kind, selected=False):
    r = pygame.Rect(rect)
    surface.blit(_selected_icon(kind) if selected else get_icon(kind), (r.centerx - 16, r.y + 2))
    font = get_font(12)
    label = fit_text(label, font, r.w)
    ts = text_surf(label, font, WHITE)
    tr = ts.get_rect(midtop=(r.centerx, r.y + 38))
    if selected:
        box = tr.inflate(4, 2)
        pygame.draw.rect(surface, NAVY, box)
        dotted_rect(surface, box, WHITE)
    surface.blit(ts, tr)


_dither_cache = {}


def _dither(w, h):
    key = (w, h)
    s = _dither_cache.get(key)
    if s is None:
        s = pygame.Surface((w, h))
        s.fill(FACE)
        for y in range(h):
            for x in range((y % 2), w, 2):
                s.set_at((x, y), HILITE)
        _dither_cache[key] = s
    return s


def start_button_rect():
    return pygame.Rect(2, LOGICAL_H - TASKBAR_H + 3, 74, 22)


def _draw_logo(surface, x, y):
    colors = ((RED, (0, 0)), ((0, 170, 0), (7, 1)), (BLUE, (0, 7)), (YELLOW, (7, 8)))
    for color, (dx, dy) in colors:
        pygame.draw.rect(surface, color, (x + dx, y + dy, 6, 6))
        pygame.draw.rect(surface, BLACK, (x + dx, y + dy, 6, 6), 1)


def tray_rect():
    """Área de notificação (bandeja) do Win98: idioma, alto-falante e relógio numa caixa só."""
    return pygame.Rect(LOGICAL_W - 124, LOGICAL_H - TASKBAR_H + 3, 122, 22)


def lang_tray_rect():
    """Indicador de idioma dentro da bandeja (clicável, como o indicador de teclado do Windows)."""
    tr = tray_rect()
    return pygame.Rect(tr.x + 2, tr.y + 2, 26, tr.h - 4)


def _draw_grip(surface, x, y):
    """Alça de barra de ferramentas do Win98 (duas linhas em relevo)."""
    for dx in (0, 3):
        bevel_thin(surface, (x + dx, y, 3, TASKBAR_H - 8), True)


def task_button_rect(index):
    """Retângulo do botão da `index`-ésima janela na barra de tarefas."""
    x = start_button_rect().right + 14
    return pygame.Rect(x + index * 163, LOGICAL_H - TASKBAR_H + 3, 160, 22)


def draw_taskbar(surface, tasks=(), start_pressed=False):
    """Barra de tarefas: botão Iniciar, janelas abertas e relógio."""
    y = LOGICAL_H - TASKBAR_H
    pygame.draw.rect(surface, FACE, (0, y, LOGICAL_W, TASKBAR_H))
    pygame.draw.line(surface, LIGHT, (0, y), (LOGICAL_W, y))
    pygame.draw.line(surface, HILITE, (0, y + 1), (LOGICAL_W, y + 1))

    sb = start_button_rect()
    pygame.draw.rect(surface, FACE, sb)
    if start_pressed:
        pygame.draw.rect(surface, BLACK, sb, 1)
        pygame.draw.rect(surface, SHADOW, sb.inflate(-2, -2), 1)
    else:
        bevel(surface, sb, True)
    off = 1 if start_pressed else 0
    _draw_logo(surface, sb.x + 6 + off, sb.centery - 7 + off)
    draw_text(surface, t("start"), get_font(13, True), BLACK, (sb.x + 25 + off, sb.centery - 7 + off))

    _draw_grip(surface, sb.right + 5, y + 4)
    font = get_font(13)
    for i, (title, active) in enumerate(tasks):
        tr = task_button_rect(i)
        if active:
            surface.blit(_dither(tr.w, tr.h), tr)
            pygame.draw.rect(surface, BLACK, tr, 1)
            pygame.draw.rect(surface, SHADOW, tr.inflate(-2, -2), 1)
            f = get_font(13, True)
        else:
            pygame.draw.rect(surface, FACE, tr)
            bevel(surface, tr, True)
            f = font
        icon_x = tr.x + 4
        draw_icon(surface, "app", (icon_x, tr.y + 3), 16)
        draw_text(surface, fit_text(title, f, tr.w - 28), f, BLACK, (tr.x + 24, tr.centery - f.get_height() // 2))

    tray = tray_rect()
    bevel_thin(surface, tray, False)
    lang_box = lang_tray_rect()
    pygame.draw.rect(surface, NAVY, lang_box)
    draw_text(surface, get_language().upper(), get_font(11, True), WHITE, lang_box.center, anchor="center")
    draw_icon(surface, "speaker", (lang_box.right + 5, tray.centery - 8), 16)
    clock_x = lang_box.right + 26
    draw_text(surface, time.strftime("%H:%M"), get_font(13), BLACK,
              ((clock_x + tray.right) // 2, tray.centery), anchor="center")


class StartMenu:
    """Menu Iniciar. Cada item é (id, rótulo, ícone) ou None para um separador. hit() devolve o id."""

    ITEM_H = 28
    SEP_H = 8
    WIDTH = 190
    BANNER_W = 26

    def __init__(self, items, banner_text="Typing Hero"):
        self.items = items
        self.banner_text = banner_text

    def _height(self):
        return 6 + sum(self.SEP_H if it is None else self.ITEM_H for it in self.items)

    def rect(self):
        h = self._height()
        return pygame.Rect(2, LOGICAL_H - TASKBAR_H - h, self.WIDTH, h)

    def _item_rects(self):
        r = self.rect()
        y = r.y + 3
        out = []
        for it in self.items:
            if it is None:
                y += self.SEP_H
                continue
            out.append((it[0], it[2], pygame.Rect(r.x + self.BANNER_W + 3, y, r.w - self.BANNER_W - 6, self.ITEM_H)))
            y += self.ITEM_H
        return out

    def hit(self, pos):
        for label, _icon, rect in self._item_rects():
            if rect.collidepoint(pos):
                return label
        return None

    def contains(self, pos):
        return self.rect().collidepoint(pos)

    def draw(self, surface):
        r = self.rect()
        pygame.draw.rect(surface, FACE, r)
        bevel(surface, r, True)

        banner = pygame.Rect(r.x + 3, r.y + 3, self.BANNER_W, r.h - 6)
        # Faixa lateral do Win98: degradê vertical e "Nome" em negrito + "98" normal
        surface.blit(_vgradient(banner.w, banner.h, (0, 0, 0), (0, 0, 168)), banner)
        for size in (16, 14, 12, 11):
            bold = text_surf(self.banner_text, get_font(size, True), WHITE)
            light = text_surf("98", get_font(size), (200, 200, 200))
            if bold.get_width() + light.get_width() + 2 <= banner.h - 12:
                break
        base = pygame.Surface((bold.get_width() + 2 + light.get_width(),
                               max(bold.get_height(), light.get_height())), pygame.SRCALPHA)
        base.blit(bold, (0, 0))
        base.blit(light, (bold.get_width() + 2, 0))
        txt = pygame.transform.rotate(base, 90)
        old_clip = surface.get_clip()
        surface.set_clip(banner)
        surface.blit(txt, (banner.centerx - txt.get_width() // 2, banner.bottom - txt.get_height() - 6))
        surface.set_clip(old_clip)

        mouse = pygame.mouse.get_pos()
        font = get_font(13)
        y = r.y + 3
        for it in self.items:
            if it is None:
                ly = y + self.SEP_H // 2
                x0, x1 = r.x + self.BANNER_W + 6, r.right - 5
                pygame.draw.line(surface, SHADOW, (x0, ly - 1), (x1, ly - 1))
                pygame.draw.line(surface, HILITE, (x0, ly), (x1, ly))
                y += self.SEP_H
                continue
            _id, label, icon = it
            ir = pygame.Rect(r.x + self.BANNER_W + 3, y, r.w - self.BANNER_W - 6, self.ITEM_H)
            hover = ir.collidepoint(mouse)
            if hover:
                pygame.draw.rect(surface, NAVY, ir)
            draw_icon(surface, icon, (ir.x + 4, ir.y + 4), 20)
            draw_text(surface, label, font, WHITE if hover else BLACK, (ir.x + 32, ir.centery - font.get_height() // 2))
            y += self.ITEM_H


# --------------------------------------------------------------------------
# Eventos do sistema (sair / F11)
# --------------------------------------------------------------------------
def process_system_event(event):
    """Trata fechar janela e F11 (tela cheia). Retorna True se o evento foi consumido."""
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
    if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            pass
        return True
    return False


# --------------------------------------------------------------------------
# Caixa de mensagem (MessageBox)
# --------------------------------------------------------------------------
def message_box(screen, clock, title, lines, icon, buttons,
                default=0, cancel=None, on_click=None):
    """
    Mostra uma caixa de diálogo sobre o quadro atual e devolve o índice do botão escolhido.
    Enter = botão padrão, Esc / [X] = botão `cancel` (se informado), setas/Tab trocam o foco.
    """
    background = screen.copy()
    font = get_font(13)
    th = font.get_height()

    text_w = max(font.size(line)[0] for line in lines) if lines else 0
    text_h = len(lines) * (th + 2)
    btn_h = 23
    btn_w = max(78, max(font.size(b)[0] for b in buttons) + 24)
    gap = 8
    btns_total = len(buttons) * btn_w + (len(buttons) - 1) * gap

    pad = 18
    w = max(300, pad * 2 + 32 + 14 + text_w, pad * 2 + btns_total) + 6
    content_h = max(32, text_h)
    h = 3 + 18 + 2 + pad + content_h + 22 + btn_h + 14 + 3
    x = (LOGICAL_W - w) // 2
    y = (LOGICAL_H - TASKBAR_H - h) // 2
    rect = pygame.Rect(x, y, w, h)
    parts = window_parts(rect, controls=("close",))

    by = parts.client.bottom - 14 - btn_h
    bx = rect.centerx - btns_total // 2
    btns = [Button((bx + i * (btn_w + gap), by, btn_w, btn_h), label) for i, label in enumerate(buttons)]
    focus = default
    drag = WindowDrag(rect, ("close",), [b.rect for b in btns])

    while True:
        parts = window_parts(rect, controls=("close",))
        screen.blit(background, (0, 0))
        draw_window(screen, rect, title, controls=("close",))

        ix, iy = parts.client.x + pad, parts.client.y + pad
        if icon:
            draw_icon(screen, icon, (ix, iy))
        ty = iy + max(0, (32 - text_h) // 2)
        for i, line in enumerate(lines):
            draw_text(screen, line, font, BLACK, (ix + 32 + 14, ty + i * (th + 2)))

        for i, b in enumerate(btns):
            b.default = (i == focus)
            b.draw(screen, font)
        pygame.display.flip()

        for event in pygame.event.get():
            if process_system_event(event) or drag.handle(event):
                continue
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if on_click:
                        on_click()
                    return focus
                if event.key == pygame.K_ESCAPE and cancel is not None:
                    if on_click:
                        on_click()
                    return cancel
                if event.key in (pygame.K_LEFT, pygame.K_UP):
                    focus = (focus - 1) % len(btns)
                if event.key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_TAB):
                    focus = (focus + 1) % len(btns)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if parts.close and parts.close.collidepoint(event.pos) and cancel is not None:
                    if on_click:
                        on_click()
                    return cancel
            for i, b in enumerate(btns):
                if b.handle(event):
                    if on_click:
                        on_click()
                    return i
        clock.tick(60)


# --------------------------------------------------------------------------
# Papel de parede
# --------------------------------------------------------------------------
_wallpaper = None


def get_wallpaper():
    """
    Papel de parede da área de trabalho. Se existir img/wallpaper.png (ou .jpg) ele é usado
    (esticado para 960x540); senão desenhamos um padrão retrô verde-azulado.
    """
    global _wallpaper
    if _wallpaper is not None:
        return _wallpaper

    surf = None
    for ext in ("png", "jpg", "jpeg", "bmp"):
        path = os.path.join(_PROJECT_DIR, "img", "wallpaper." + ext)
        if os.path.isfile(path):
            try:
                img = pygame.image.load(path).convert()
                surf = pygame.transform.scale(img, (LOGICAL_W, LOGICAL_H))
            except pygame.error:
                surf = None
            break

    if surf is None:
        surf = pygame.Surface((LOGICAL_W, LOGICAL_H))
        surf.fill(TEAL)
        dark, light = (0, 112, 112), (0, 146, 146)
        # Windows 98: área de trabalho verde-azulada lisa (sem padrão)
        # marca d'água no canto
        mark = get_font(30, True)
        draw_text(surf, "Typing Hero 98", mark, (0, 100, 100),
                  (LOGICAL_W - 16, LOGICAL_H - TASKBAR_H - 12), anchor="bottomright")
    _wallpaper = surf
    return _wallpaper


def draw_desktop(surface):
    surface.blit(get_wallpaper(), (0, 0))


# --------------------------------------------------------------------------
# Tela de boot
# --------------------------------------------------------------------------
def _build_splash():
    s = pygame.Surface((LOGICAL_W, LOGICAL_H))
    for y in range(LOGICAL_H):
        k = y / LOGICAL_H
        pygame.draw.line(s, (int(10 + 90 * k), int(90 + 110 * k), int(190 + 60 * k)), (0, y), (LOGICAL_W, y))

    def cloud(cx, cy, k):
        for dx, dy, w, h in ((-40, 6, 90, 34), (0, -8, 100, 44), (42, 6, 90, 34), (4, 14, 140, 28)):
            pygame.draw.ellipse(s, (235, 245, 255), (cx + dx * k - w * k // 2, cy + dy * k - h * k // 2, w * k, h * k))

    for cx, cy, k in ((130, 90, 1), (820, 70, 1), (700, 330, 2), (200, 360, 2), (480, 40, 1)):
        cloud(cx, cy, k)

    title = get_font(64, True)
    draw_text(s, "Typing Hero", title, (0, 0, 80), (LOGICAL_W // 2 + 3, 183), anchor="center")
    draw_text(s, "Typing Hero", title, WHITE, (LOGICAL_W // 2, 180), anchor="center")
    sub = get_font(22, True)
    draw_text(s, t("boot_edition"), sub, (0, 0, 80), (LOGICAL_W // 2 + 2, 240), anchor="center")
    draw_text(s, t("boot_edition"), sub, WHITE, (LOGICAL_W // 2, 238), anchor="center")
    draw_text(s, "© 2024 paulo augusto", get_font(12), WHITE, (12, LOGICAL_H - 18), anchor="bottomleft")
    return s


def _boot_band():
    key = ("boot_band",)
    band = _gradient_cache.get(key)
    if band is None:
        band = pygame.Surface((LOGICAL_W, 12))
        stops = [(0, 0, 128), (16, 132, 208), (120, 200, 255), (16, 132, 208), (0, 0, 128)]
        seg = LOGICAL_W / (len(stops) - 1)
        for x in range(LOGICAL_W):
            i = min(int(x / seg), len(stops) - 2)
            k = (x - i * seg) / seg
            col = tuple(int(a + (b - a) * k) for a, b in zip(stops[i], stops[i + 1]))
            pygame.draw.line(band, col, (x, 0), (x, 11))
        _gradient_cache[key] = band
    return band


def boot_screen(screen, clock, black_ms=1300, splash_ms=2800):
    """
    Sequência de boot: texto de BIOS em tela preta e depois a tela de abertura com a barra
    de progresso correndo. Qualquer tecla ou clique pula.
    """
    splash = _build_splash()
    mono = get_font(15)
    lines = t("boot_bios")
    start = pygame.time.get_ticks()
    pygame.mouse.set_visible(False)
    try:
        while True:
            now = pygame.time.get_ticks() - start
            for event in pygame.event.get():
                if process_system_event(event):
                    continue
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return
            if now >= black_ms + splash_ms:
                return

            if now < black_ms:
                screen.fill(BLACK)
                shown = min(len(lines), int(len(lines) * now / (black_ms * 0.8)) + 1)
                for i in range(shown):
                    draw_text(screen, lines[i], mono, (192, 192, 192), (16, 16 + i * 20))
                if (now // 250) % 2 == 0:
                    draw_text(screen, "_", mono, (192, 192, 192), (16, 16 + shown * 20))
            else:
                elapsed = now - black_ms
                screen.blit(splash, (0, 0))
                draw_text(screen, t("boot_starting"), get_font(14, True), WHITE,
                          (LOGICAL_W // 2, 426), anchor="center", shadow=(0, 0, 80))
                # Win98: faixa colorida que corre na parte de baixo da tela de abertura
                band = _boot_band()
                shift = (elapsed // 8) % band.get_width()
                screen.blit(band, (-shift, LOGICAL_H - 12))
                screen.blit(band, (band.get_width() - shift, LOGICAL_H - 12))
            pygame.display.flip()
            clock.tick(30)
    finally:
        pygame.mouse.set_visible(True)


# --------------------------------------------------------------------------
# Botão de rádio e tela azul (BSOD)
# --------------------------------------------------------------------------
def draw_radio(surface, center, selected):
    cx, cy = center
    pygame.draw.circle(surface, WHITE, (cx, cy), 7)
    pygame.draw.circle(surface, SHADOW, (cx, cy), 7, 1)
    pygame.draw.arc(surface, DKSHADOW, (cx - 6, cy - 6, 12, 12), 0.8, 3.9, 1)
    if selected:
        pygame.draw.circle(surface, BLACK, (cx, cy), 3)


def bsod(screen, clock, title, lines, prompt, lock_ms=1200):
    """
    Tela azul da morte. Ignora teclas por `lock_ms` (o jogador costuma estar digitando
    quando a energia zera) e depois espera qualquer tecla ou clique.
    """
    BLUE_SCREEN = (0, 0, 170)
    GREY_TXT = (192, 192, 192)
    font = get_mono(15)
    lh = font.get_linesize() + 3
    pygame.mouse.set_visible(False)
    pygame.event.clear()
    start = pygame.time.get_ticks()
    try:
        while True:
            now = pygame.time.get_ticks() - start
            for event in pygame.event.get():
                if process_system_event(event):
                    continue
                if now >= lock_ms and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return

            screen.fill(BLUE_SCREEN)
            tsurf = font.render(title, False, BLUE_SCREEN)
            box = tsurf.get_rect(midtop=(LOGICAL_W // 2, 110)).inflate(8, 2)
            pygame.draw.rect(screen, GREY_TXT, box)
            screen.blit(tsurf, tsurf.get_rect(center=box.center))

            y = box.bottom + 24
            x = 60
            for line in lines:
                if line:
                    screen.blit(font.render(line, False, GREY_TXT), (x, y))
                y += lh
            if now >= lock_ms:
                shown = prompt if (now // 500) % 2 == 0 else prompt[:-1]
                screen.blit(font.render(shown, False, GREY_TXT), (LOGICAL_W // 2 - font.size(prompt)[0] // 2, y + lh))
            pygame.display.flip()
            clock.tick(30)
    finally:
        pygame.mouse.set_visible(True)
