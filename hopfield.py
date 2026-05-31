import numpy as np
import random


class HopfieldNetwork:
    """
    Red de Hopfield discreta (bipolar: ±1) para el 8-puzzle.

    Memoriza patrones (estados "buenos") mediante la regla de Hebb:
        W = (1/P) Σᵢ pᵢ pᵢᵀ   (diagonal = 0)

    Función de energía:
        E(s) = –½ · sᵀ W s

    La energía disminuye monotónicamente durante la actualización
    asíncrona y alcanza mínimos locales en los patrones memorizados.
    """

    def __init__(self, n: int = 9):
        self.n = n
        self.W = np.zeros((n, n), dtype=np.float64)
        self.n_patterns = 0

    # ── Aprendizaje ─────────────────────────────────────────────────────────
    def train(self, patterns: list[list[float]]) -> None:
        """Regla de Hebb con normalización."""
        self.W[:] = 0.0
        self.n_patterns = len(patterns)
        for p in patterns:
            pv = np.array(p, dtype=np.float64)
            self.W += np.outer(pv, pv)
        if self.n_patterns:
            self.W /= self.n_patterns
        np.fill_diagonal(self.W, 0.0)

    # ── Energía ─────────────────────────────────────────────────────────────
    def energy(self, state: list[float]) -> float:
        """E = –½ sᵀ W s"""
        s = np.array(state, dtype=np.float64)
        return float(-0.5 * (s @ self.W @ s))

    # ── Dinámica ────────────────────────────────────────────────────────────
    def update(self, state: list[float], iterations: int = 15) -> list[float]:
        """
        Actualización asíncrona: converge al atractor (patrón) más cercano.
        Cada neurona: sᵢ ← sgn(Σⱼ Wᵢⱼ sⱼ)
        """
        s = np.array(state, dtype=np.float64)
        idx = list(range(self.n))
        for _ in range(iterations):
            random.shuffle(idx)
            for i in idx:
                net = float(self.W[i] @ s)
                s[i] = 1.0 if net >= 0 else -1.0
        return s.tolist()

    # ── Similitud ───────────────────────────────────────────────────────────
    def similarity(self, s: list[float]) -> float:
        """
        Similitud promedio con los patrones memorizados: ∈ [–1, 1].
        +1 = estado idéntico a un patrón; –1 = estado opuesto.
        """
        if not hasattr(self, '_patterns_arr'):
            return 0.0
        sv = np.array(s, dtype=np.float64)
        return float(np.mean([np.dot(sv, p) / self.n for p in self._patterns_arr]))

    def _store_patterns(self, patterns):
        self._patterns_arr = [np.array(p, dtype=np.float64) for p in patterns]