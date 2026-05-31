from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.popup import Popup

from config import PAL
from game import PuzzleGame
from widgets import EnergyGraph, PuzzleBoard


def _flat_btn(text, bg, **kw) -> Button:
    b = Button(text=text, bold=True, font_size=sp(13),
               background_normal='', background_color=bg,
               color=(1, 1, 1, 1), **kw)
    return b


# ════════════════════════════════════════════════════════════════════════════
#  PANTALLA: JUEGO PRINCIPAL
# ════════════════════════════════════════════════════════════════════════════

class GameScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.game = PuzzleGame()
        self._auto_event = None
        self._auto_idx = 0
        self._build_ui()
        self.game.shuffle()
        self.board.full_refresh()
        self.update_stats()

    # ── UI ──────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        root = BoxLayout(orientation='vertical', spacing=dp(6), padding=dp(10))

        # ── Encabezado ──────────────────────────────────────────────────────
        header = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        lbl_title = Label(text='[b]8-Puzzle[/b]  [color=ff8010]Hopfield[/color]',
                          markup=True, font_size=sp(18), halign='left',
                          size_hint_x=0.55)
        lbl_title.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
        header.add_widget(lbl_title)

        btn_energy = _flat_btn('Energía', PAL["btn_blue"],
                               size_hint_x=0.25)
        btn_energy.bind(on_press=self._go_energy)
        btn_info = _flat_btn('!', PAL["panel"],
                             size_hint_x=0.15)
        btn_info.bind(on_press=self._show_info)
        header.add_widget(btn_energy)
        header.add_widget(btn_info)
        root.add_widget(header)

        # ── Stats bar ────────────────────────────────────────────────────────
        stats = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(6))
        self._lbl_moves    = self._stat_box('Jugadas', '0')
        self._lbl_energy   = self._stat_box('Energía', '—')
        self._lbl_manhattan= self._stat_box('Manhattan', '—')
        self._lbl_steps    = self._stat_box('Pasos min', '—')
        for w in (self._lbl_moves, self._lbl_energy,
                  self._lbl_manhattan, self._lbl_steps):
            stats.add_widget(w)
        root.add_widget(stats)

        # ── Tablero ──────────────────────────────────────────────────────────
        self.board = PuzzleBoard(self.game, self, size_hint=(1, 0.52))
        root.add_widget(self.board)

        # ── Gráfico de energía y Manhattan ───────────────────────────────────
        self.graph = EnergyGraph(size_hint=(1, 0.28))
        root.add_widget(self.graph)

        # ── Leyenda colores ──────────────────────────────────────────────────
        legend = BoxLayout(size_hint_y=None, height=dp(22), spacing=dp(8))
        for color, text in (
            (PAL["tile_ok"],   'Correcta'),
            (PAL["tile_bad"],  'Incorrecta'),
            (PAL["tile_hint"], 'Sugerencia'),
        ):
            lb = Label(text=f'[color={self._hex(color)}]{text}[/color]',
                       markup=True, font_size=sp(10),
                       color=PAL["subtext"])
            legend.add_widget(lb)
        root.add_widget(legend)

        # ── Botones de acción ────────────────────────────────────────────────
        btns1 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        b_shuffle = _flat_btn('Barajar', PAL["btn_blue"])
        b_hint    = _flat_btn('Pista',   PAL["btn_orange"])
        b_solve   = _flat_btn('Resolver', PAL["btn_green"])
        b_reset   = _flat_btn('Reset',    PAL["btn_red"])
        b_shuffle.bind(on_press=self._shuffle)
        b_hint.bind(on_press=self._hint)
        b_solve.bind(on_press=self._auto_solve)
        b_reset.bind(on_press=self._reset)
        for b in (b_shuffle, b_hint, b_solve, b_reset):
            btns1.add_widget(b)
        root.add_widget(btns1)

        # ── Mensaje de estado ────────────────────────────────────────────────
        self._lbl_status = Label(
            text='',
            font_size=sp(13),
            color=PAL["subtext"],
            size_hint_y=None,
            height=dp(20),
            halign='center',
        )
        self._lbl_status.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
        root.add_widget(self._lbl_status)

        self.add_widget(root)

    @staticmethod
    def _stat_box(title: str, val: str) -> BoxLayout:
        box = BoxLayout(orientation='vertical', padding=dp(2))
        with box.canvas.before:
            Color(*PAL["panel"])
            box._bg_rect = RoundedRectangle(radius=[dp(8)])
        box.bind(pos=lambda w, _: setattr(w._bg_rect, 'pos', w.pos),
                 size=lambda w, _: setattr(w._bg_rect, 'size', w.size))
        lbl_t = Label(text=title, font_size=sp(9), color=PAL["subtext"],
                      size_hint_y=0.4)
        lbl_v = Label(text=val, font_size=sp(15), bold=True,
                      color=PAL["text"], size_hint_y=0.6)
        lbl_v.name = 'val'
        box.add_widget(lbl_t)
        box.add_widget(lbl_v)
        box._val_label = lbl_v
        return box

    @staticmethod
    def _hex(rgba) -> str:
        return '{:02x}{:02x}{:02x}'.format(
            int(rgba[0]*255), int(rgba[1]*255), int(rgba[2]*255))

    # ── Stats ────────────────────────────────────────────────────────────────
    def update_stats(self) -> None:
        g = self.game
        self._lbl_moves._val_label.text    = str(g.moves)
        self._lbl_energy._val_label.text   = f'{g.energy():.2f}'
        self._lbl_manhattan._val_label.text= str(g.manhattan())
        steps = g.steps_to_solve()
        self._lbl_steps._val_label.text    = str(steps) if steps >= 0 else '—'
        self.graph.update(g.energy_log, g.manhattan_log)

    # ── Acciones ─────────────────────────────────────────────────────────────
    def _shuffle(self, *_) -> None:
        self._stop_auto()
        self.game.shuffle()
        self.board.full_refresh()
        self.update_stats()
        self._lbl_status.text = 'Puzzle barajado. ¡A jugar!'

    def _hint(self, *_) -> None:
        self._stop_auto()
        idx = self.game.get_hint()
        if idx is not None:
            self.board.full_refresh()
            n = self.game.steps_to_solve()
            self._lbl_status.text = f'Pista A*: mueve la ficha naranja. Pasos óptimos: {n}'
        elif self.game.solved():
            self._lbl_status.text = '¡Ya está resuelto!'
        else:
            self._lbl_status.text = 'No se encontró solución.'

    def _auto_solve(self, *_) -> None:
        self._stop_auto()
        if self.game.solved():
            self._lbl_status.text = '¡Ya está resuelto!'
            return
        path = self.game._solver.solve(self.game.state)
        if not path:
            self._lbl_status.text = 'Sin solución (límite de nodos).'
            return
        self.game.auto_path = path
        self._auto_idx = 1
        n = len(path) - 1
        self._lbl_status.text = f'Resolviendo automáticamente en {n} pasos…'
        self._auto_event = Clock.schedule_interval(self._auto_step, 0.38)

    def _auto_step(self, dt) -> None:
        path = self.game.auto_path
        if path is None or self._auto_idx >= len(path):
            self._stop_auto()
            return
        next_state = list(path[self._auto_idx])
        z_old = self.game.state.index(0)
        z_new = next_state.index(0)
        self.game.tap(z_new)
        self.board.full_refresh()
        self.update_stats()
        self._auto_idx += 1
        if self.game.solved():
            self._stop_auto()
            self.on_puzzle_solved()

    def _stop_auto(self) -> None:
        if self._auto_event:
            self._auto_event.cancel()
            self._auto_event = None

    def _reset(self, *_) -> None:
        self._stop_auto()
        self.game.state = PuzzleGame.GOAL[:]
        self.game.moves = 0
        e = self.game.energy()
        m = self.game.manhattan()
        self.game.energy_log    = [e]
        self.game.manhattan_log = [m]
        self.game.hint_idx      = None
        self.game.auto_path     = None
        self.board.full_refresh()
        self.update_stats()
        self._lbl_status.text = 'Puzzle reseteado al estado meta.'

    # ── Navegación ────────────────────────────────────────────────────────────
    def _go_energy(self, *_) -> None:
        energy_screen = self.manager.get_screen('energy')
        energy_screen.load_data(self.game.energy_log, self.game.manhattan_log)
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'energy'

    def _show_info(self, *_) -> None:
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
        txt = (
            '[b]Red de Hopfield[/b]\n'
            'Memoriza estados del puzzle con la regla de Hebb.\n'
            'Calcula E = –½ sᵀWs: energía baja → más cerca de la meta.\n\n'
            '[b]A* + Manhattan[/b]\n'
            'Búsqueda óptima con f(n)=g(n)+h(n).\n'
            'h = suma distancias Manhattan de cada ficha.\n\n'
            '[b]Colores[/b]\n'
            '🟢 Verde: ficha en posición correcta\n'
            '🔵 Azul: posición incorrecta\n'
            '🟠 Naranja: sugerencia A*\n\n'
            '[b]Computación Blanda – Kivy[/b]'
        )
        lbl = Label(text=txt, markup=True, font_size=sp(13),
                    color=PAL["text"], halign='left', valign='top')
        lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))
        content.add_widget(lbl)
        btn_close = _flat_btn('Cerrar', PAL["btn_blue"],
                              size_hint_y=None, height=dp(40))
        content.add_widget(btn_close)

        popup = Popup(title='Acerca de', content=content,
                      size_hint=(0.88, 0.78),
                      title_color=PAL["text"],
                      background_color=PAL["panel"],
                      separator_color=PAL["accent"])
        btn_close.bind(on_press=popup.dismiss)
        popup.open()

    # ── Victoria ─────────────────────────────────────────────────────────────
    def on_puzzle_solved(self) -> None:
        self._lbl_status.text = ''
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        lbl = Label(
            text=(f'[b][color=38e678]¡Resuelto![/color][/b]\n\n'
                  f'Jugadas: [b]{self.game.moves}[/b]\n'
                  f'Energía Hopfield final: [b]{self.game.energy():.3f}[/b]\n'
                  f'Fichas correctas: [b]8/8[/b]'),
            markup=True, font_size=sp(16), color=PAL["text"],
            halign='center')
        lbl.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
        content.add_widget(lbl)

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        b_new   = _flat_btn('Nuevo',      PAL["btn_blue"])
        b_graph = _flat_btn('Ver energía', PAL["btn_orange"])
        row.add_widget(b_new)
        row.add_widget(b_graph)
        content.add_widget(row)

        popup = Popup(title='Puzzle completado', content=content,
                      size_hint=(0.82, 0.50),
                      title_color=PAL["text"],
                      background_color=PAL["panel"],
                      separator_color=PAL["accent"])

        def new_game(*_):
            popup.dismiss()
            self._shuffle()

        def see_graph(*_):
            popup.dismiss()
            self._go_energy()

        b_new.bind(on_press=new_game)
        b_graph.bind(on_press=see_graph)
        popup.open()


# ════════════════════════════════════════════════════════════════════════════
#  PANTALLA: VISUALIZACIÓN DE ENERGÍA
# ════════════════════════════════════════════════════════════════════════════

class EnergyScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._build_ui()

    def _build_ui(self) -> None:
        root = BoxLayout(orientation='vertical', spacing=dp(8), padding=dp(10))

        # Encabezado
        header = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        btn_back = _flat_btn('Volver', PAL["panel"], size_hint_x=0.28)
        btn_back.bind(on_press=self._go_back)
        lbl_title = Label(
            text='[b]Energía Hopfield[/b]',
            markup=True, font_size=sp(17), color=PAL["text"])
        header.add_widget(btn_back)
        header.add_widget(lbl_title)
        root.add_widget(header)

        # Leyenda
        legend = BoxLayout(size_hint_y=None, height=dp(22), spacing=dp(16))
        for color, text in (
            (PAL["energy"],    '— Energía Hopfield'),
            ((0.38, 0.72, 1.0, 1), '- - Manhattan'),
        ):
            h = '{:02x}{:02x}{:02x}'.format(
                int(color[0]*255), int(color[1]*255), int(color[2]*255))
            lb = Label(
                text=f'[color={h}]{text}[/color]',
                markup=True, font_size=sp(11), color=PAL["subtext"])
            legend.add_widget(lb)
        root.add_widget(legend)

        # Gráfico
        self.graph = EnergyGraph(size_hint=(1, 1))
        root.add_widget(self.graph)

        # Métricas
        self._lbl_info = Label(
            text='', font_size=sp(12), color=PAL["subtext"],
            size_hint_y=None, height=dp(34),
            halign='center', markup=True)
        self._lbl_info.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
        root.add_widget(self._lbl_info)

        # Explicación
        exp_box = BoxLayout(size_hint_y=None, height=dp(64), padding=dp(8))
        with exp_box.canvas.before:
            Color(*PAL["panel"])
            exp_box._bg = RoundedRectangle(radius=[dp(10)])
        exp_box.bind(
            pos=lambda w, _: setattr(w._bg, 'pos', w.pos),
            size=lambda w, _: setattr(w._bg, 'size', w.size))
        exp_lbl = Label(
            text=('[b]E = –½ · sᵀWs[/b]    '
                  'Energía baja → estado más cercano al patrón meta.\n'
                  'W entrenada con Hebb sobre estado resuelto y vecinos.'),
            markup=True, font_size=sp(11), color=PAL["subtext"],
            halign='center')
        exp_lbl.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
        exp_box.add_widget(exp_lbl)
        root.add_widget(exp_box)

        self.add_widget(root)

    def load_data(self, energy: list[float], manhattan: list[int]) -> None:
        self.graph.update(energy, manhattan)
        n = len(energy)
        if n >= 2:
            delta = energy[-1] - energy[0]
            sign  = '↓' if delta < 0 else '↑'
            self._lbl_info.text = (
                f'[b]{n}[/b] puntos   |   '
                f'E inicial: [b]{energy[0]:.3f}[/b]   '
                f'E final: [b]{energy[-1]:.3f}[/b]   '
                f'Δ {sign} {abs(delta):.3f}'
            )
        else:
            self._lbl_info.text = 'Juega algunas fichas para ver la gráfica.'

    def _go_back(self, *_) -> None:
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'game'