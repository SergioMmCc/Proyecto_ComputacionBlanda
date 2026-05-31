from kivy.core.window import Window

Window.clearcolor = (0.07, 0.07, 0.13, 1)

PAL = {
    "bg":        (0.07, 0.07, 0.13, 1),
    "panel":     (0.11, 0.11, 0.20, 1),
    "tile_ok":   (0.13, 0.62, 0.38, 1),   # verde  – posición correcta
    "tile_bad":  (0.18, 0.38, 0.86, 1),   # azul   – posición incorrecta
    "tile_hint": (0.96, 0.50, 0.05, 1),   # naranja– sugerencia A*
    "tile_blank":(0.08, 0.08, 0.16, 1),   # hueco
    "text":      (1.0,  1.0,  1.0,  1),
    "subtext":   (0.65, 0.68, 0.82, 1),
    "accent":    (0.96, 0.50, 0.05, 1),
    "energy":    (0.96, 0.72, 0.10, 1),
    "grid":      (0.20, 0.20, 0.32, 1),
    "axis":      (0.50, 0.52, 0.65, 1),
    "btn_blue":  (0.18, 0.38, 0.86, 1),
    "btn_green": (0.13, 0.62, 0.38, 1),
    "btn_orange":(0.80, 0.38, 0.05, 1),
    "btn_red":   (0.76, 0.20, 0.20, 1),
}
