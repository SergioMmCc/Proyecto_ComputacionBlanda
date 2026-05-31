from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, RoundedRectangle, Ellipse
from kivy.metrics import dp, sp
from kivy.animation import Animation

from config import PAL
from game import PuzzleGame


# ════════════════════════════════════════════════════════════════════════════
#  GRÁFICO DE ENERGÍA
# ════════════════════════════════════════════════════════════════════════════

class EnergyGraph(Widget):
    """
    Gráfico de línea (Canvas Kivy) para visualizar la energía Hopfield
    y la distancia Manhattan a lo largo de las jugadas.
    """

    def __init__(self, **kw):
        super().__init__(**kw)
        self.energy_data: list[float] = []
        self.manhattan_data: list[int] = []
        self.bind(pos=self._redraw, size=self._redraw)

    def update(self, energy: list[float], manhattan: list[int]) -> None:
        self.energy_data = energy[:]
        self.manhattan_data = manhattan[:]
        self._redraw()

    def _redraw(self, *_) -> None:
        self.canvas.clear()
        with self.canvas:
            # Fondo
            Color(*PAL["panel"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])

        if len(self.energy_data) < 2:
            with self.canvas:
                Color(*PAL["subtext"])
            return

        pad_l, pad_r = dp(45), dp(12)
        pad_b, pad_t = dp(30), dp(14)
        x0 = self.x + pad_l
        y0 = self.y + pad_b
        gw = self.width  - pad_l - pad_r
        gh = self.height - pad_b - pad_t

        if gw <= 0 or gh <= 0:
            return

        # ── grid ────────────────────────────────────────────────────────────
        with self.canvas:
            Color(*PAL["grid"])
            for i in range(1, 5):
                yy = y0 + gh * i / 4
                Line(points=[x0, yy, x0 + gw, yy], width=dp(0.5))
            for i in range(1, 5):
                xx = x0 + gw * i / 4
                Line(points=[xx, y0, xx, y0 + gh], width=dp(0.5))

            # ejes
            Color(*PAL["axis"])
            Line(points=[x0, y0, x0 + gw, y0], width=dp(1.2))
            Line(points=[x0, y0, x0, y0 + gh], width=dp(1.2))

        n = len(self.energy_data)

        def norm(data, lo, hi):
            rng = hi - lo if hi != lo else 1
            return [(v - lo) / rng for v in data]

        # ── curva de energía (naranja) ───────────────────────────────────────
        e_min, e_max = min(self.energy_data), max(self.energy_data)
        en = norm(self.energy_data, e_min, e_max)
        pts_e = []
        for i, v in enumerate(en):
            px = x0 + (i / (n - 1)) * gw
            py = y0 + v * gh
            pts_e += [px, py]

        with self.canvas:
            Color(*PAL["energy"])
            Line(points=pts_e, width=dp(2.2))
            # Puntos
            if n <= 40:
                for i, v in enumerate(en):
                    px = x0 + (i / (n - 1)) * gw
                    py = y0 + v * gh
                    r = dp(3.5)
                    Ellipse(pos=(px - r, py - r), size=(r * 2, r * 2))

        # ── curva Manhattan (azul) ───────────────────────────────────────────
        if self.manhattan_data:
            m_min, m_max = min(self.manhattan_data), max(self.manhattan_data)
            mn = norm(self.manhattan_data, m_min, m_max)
            pts_m = []
            nm = len(mn)
            for i, v in enumerate(mn):
                px = x0 + (i / max(nm - 1, 1)) * gw
                py = y0 + v * gh
                pts_m += [px, py]
            with self.canvas:
                Color(0.38, 0.72, 1.0, 0.85)
                Line(points=pts_m, width=dp(1.8), dash_length=dp(6), dash_offset=dp(4))


# ════════════════════════════════════════════════════════════════════════════
#  WIDGET: FICHA DEL PUZZLE
# ════════════════════════════════════════════════════════════════════════════

class TileButton(Button):
    """Ficha visual del 8-puzzle con color dinámico."""

    def __init__(self, idx: int, game: PuzzleGame, board, **kw):
        super().__init__(**kw)
        self.tile_idx = idx
        self.game = game
        self.board = board
        self.font_size = sp(28)
        self.bold = True
        self.color = (1, 1, 1, 1)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_) -> None:
        self.canvas.before.clear()
        val = self.game.state[self.tile_idx]
        is_blank  = (val == 0)
        is_hint   = (self.tile_idx == self.game.hint_idx)
        is_correct = (val != 0 and val == PuzzleGame.GOAL[self.tile_idx])

        if is_blank:
            c = PAL["tile_blank"]
        elif is_hint:
            c = PAL["tile_hint"]
        elif is_correct:
            c = PAL["tile_ok"]
        else:
            c = PAL["tile_bad"]

        pad = dp(4)
        with self.canvas.before:
            Color(*c)
            RoundedRectangle(
                pos=(self.x + pad, self.y + pad),
                size=(self.width - pad * 2, self.height - pad * 2),
                radius=[dp(14)]
            )
            # Borde sutil
            if not is_blank:
                Color(1, 1, 1, 0.12)
                RoundedRectangle(
                    pos=(self.x + pad, self.y + pad),
                    size=(self.width - pad * 2, self.height - pad * 2),
                    radius=[dp(14)]
                )

    def refresh(self) -> None:
        val = self.game.state[self.tile_idx]
        self.text = str(val) if val else ''
        self._draw()

    def on_press(self) -> None:
        if self.game.state[self.tile_idx] == 0:
            return
        moved = self.game.tap(self.tile_idx)
        if moved:
            self.board.on_tile_moved()
            anim = (Animation(font_size=sp(22), duration=0.06) +
                    Animation(font_size=sp(28), duration=0.06))
            anim.start(self)


# ════════════════════════════════════════════════════════════════════════════
#  WIDGET: TABLERO 3×3
# ════════════════════════════════════════════════════════════════════════════

class PuzzleBoard(GridLayout):
    def __init__(self, game: PuzzleGame, game_screen, **kw):
        super().__init__(cols=3, spacing=dp(6), padding=dp(6), **kw)
        self.game = game
        self.screen = game_screen
        self.tiles: list[TileButton] = []
        for i in range(9):
            t = TileButton(i, game, self)
            self.tiles.append(t)
            self.add_widget(t)
        self._refresh_all()

    def _refresh_all(self) -> None:
        for t in self.tiles:
            t.refresh()

    def on_tile_moved(self) -> None:
        self._refresh_all()
        self.screen.update_stats()
        if self.game.solved():
            self.screen.on_puzzle_solved()

    def full_refresh(self) -> None:
        self._refresh_all()