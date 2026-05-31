import random

from hopfield import HopfieldNetwork
from solver import AStarSolver


class PuzzleGame:
    """Gestiona el estado del 8-puzzle, métricas e IA."""

    GOAL = [1, 2, 3, 4, 5, 6, 7, 8, 0]

    def __init__(self):
        self.state: list[int] = self.GOAL[:]
        self.moves: int = 0
        self.energy_log: list[float] = []
        self.manhattan_log: list[int] = []
        self.hint_idx: int | None = None
        self.auto_path: list | None = None
        self._solver = AStarSolver()
        self._hopfield = HopfieldNetwork(9)
        self._train_hopfield()

    # ── Bipolar ─────────────────────────────────────────────────────────────
    def _bipolar(self, state: list) -> list[float]:
        """Codificación bipolar: +1 si ficha en posición meta, −1 si no."""
        return [1.0 if state[i] == self.GOAL[i] else -1.0 for i in range(9)]

    # ── Entrenamiento ────────────────────────────────────────────────────────
    def _train_hopfield(self) -> None:
        """Entrenar Hopfield con estado meta y vecinos hasta 2 pasos."""
        seen: set[tuple] = set()
        patterns: list[list[float]] = []

        def add(s):
            k = tuple(s)
            if k not in seen:
                seen.add(k)
                patterns.append(self._bipolar(list(s)))

        add(self.GOAL)
        for ns, _ in self._solver.neighbors(tuple(self.GOAL)):
            add(ns)
            for ns2, _ in self._solver.neighbors(ns):
                add(ns2)

        self._hopfield.train(patterns)
        self._hopfield._store_patterns(patterns)

    # ── Métricas ─────────────────────────────────────────────────────────────
    def energy(self) -> float:
        return self._hopfield.energy(self._bipolar(self.state))

    def manhattan(self) -> int:
        return self._solver.manhattan(tuple(self.state))

    def correct_tiles(self) -> int:
        return sum(1 for i in range(9) if self.state[i] == self.GOAL[i] and self.state[i] != 0)

    # ── Barajar ──────────────────────────────────────────────────────────────
    def shuffle(self, n: int = 50, min_steps: int = 10) -> None:
        while True:
            s = self.GOAL[:]
            for _ in range(n):
                s = list(random.choice(self._solver.neighbors(tuple(s)))[0])
            path = self._solver.solve(s)
            if path and (len(path) - 1) >= min_steps:
                break

        self.state = s
        self.moves = 0
        self.energy_log = [self.energy()]
        self.manhattan_log = [self.manhattan()]
        self.hint_idx = None
        self.auto_path = None

    # ── Mover ficha ──────────────────────────────────────────────────────────
    def tap(self, idx: int) -> bool:
        z = self.state.index(0)
        if abs(idx // 3 - z // 3) + abs(idx % 3 - z % 3) == 1:
            self.state[z], self.state[idx] = self.state[idx], self.state[z]
            self.moves += 1
            self.energy_log.append(self.energy())
            self.manhattan_log.append(self.manhattan())
            self.hint_idx = None
            self.auto_path = None
            return True
        return False

    # ── Estado resuelto ──────────────────────────────────────────────────────
    def solved(self) -> bool:
        return self.state == self.GOAL

    # ── Sugerencia A* ────────────────────────────────────────────────────────
    def get_hint(self) -> int | None:
        path = self._solver.solve(self.state)
        if path and len(path) > 1:
            nxt = list(path[1])
            # La ficha en z_new se mueve hacia el hueco actual
            z_old = self.state.index(0)
            z_new = nxt.index(0)
            self.hint_idx = z_new
            self.auto_path = path
            return z_new
        return None

    # ── Pasos restantes ──────────────────────────────────────────────────────
    def steps_to_solve(self) -> int:
        path = self._solver.solve(self.state)
        return (len(path) - 1) if path else -1