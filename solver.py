import heapq


class AStarSolver:
    """
    Resolvedor óptimo A* para el 8-puzzle.

    h(n) = Σ distancia Manhattan de cada ficha a su posición meta.
    f(n) = g(n) + h(n)  admisible → garantiza solución óptima.
    """

    GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)

    # ── Heurística ──────────────────────────────────────────────────────────
    @staticmethod
    def manhattan(state: tuple) -> int:
        d = 0
        for i, v in enumerate(state):
            if v:
                gi, gj = (v - 1) // 3, (v - 1) % 3
                d += abs(i // 3 - gi) + abs(i % 3 - gj)
        return d

    # ── Vecinos ─────────────────────────────────────────────────────────────
    @staticmethod
    def neighbors(state: tuple) -> list:
        """Devuelve [(nuevo_estado, índice_ficha_que_se_movió), ...]"""
        s = list(state)
        z = s.index(0)
        r, c = z // 3, z % 3
        result = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 3 and 0 <= nc < 3:
                ns = s[:]
                ni = nr * 3 + nc
                ns[z], ns[ni] = ns[ni], ns[z]
                result.append((tuple(ns), ni))   # ni = índice de la ficha que se mueve
        return result

    # ── Búsqueda A* ─────────────────────────────────────────────────────────
    def solve(self, start: list, node_limit: int = 120_000) -> list | None:
        """
        Devuelve la secuencia óptima de estados desde `start` hasta GOAL,
        o None si no se encuentra dentro del límite de nodos.
        """
        start = tuple(start)
        if start == self.GOAL:
            return [start]

        h0 = self.manhattan(start)
        # heap: (f, g, estado, camino)
        heap = [(h0, 0, start, [start])]
        closed: dict[tuple, int] = {}
        expanded = 0

        while heap and expanded < node_limit:
            f, g, state, path = heapq.heappop(heap)

            if state in closed and closed[state] <= g:
                continue
            closed[state] = g
            expanded += 1

            for ns, _ in self.neighbors(state):
                if ns == self.GOAL:
                    return path + [ns]
                ng = g + 1
                if ns not in closed or closed[ns] > ng:
                    heapq.heappush(heap,
                        (ng + self.manhattan(ns), ng, ns, path + [ns]))

        return None   # no solvable within limit

    # ── Verificar si es resoluble ────────────────────────────────────────────
    @staticmethod
    def is_solvable(state: list) -> bool:
        flat = [v for v in state if v]
        inv = sum(1 for i in range(len(flat))
                    for j in range(i + 1, len(flat))
                    if flat[i] > flat[j])
        return inv % 2 == 0
