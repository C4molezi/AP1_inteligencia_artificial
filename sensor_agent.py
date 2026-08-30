from typing import Tuple, List, Set

class SensorAgent:
    """Agente com sensor de visão para a Fase 1 (Exploração) e Fase 2 (Limpeza)."""
    
    def __init__(self, env, start_pos: Tuple[int, int], sight_range: int, strategy: str = "nearest"):
        self.env = env
        self.current_pos = start_pos
        self.sight_range = sight_range
        self.strategy = strategy  # "order" (ordem de descoberta) ou "nearest" (mais próxima)
        
        self.visited_cells: Set[Tuple[int, int]] = set()
        self.observed_cells: Set[Tuple[int, int]] = set()
        self.dirty_cells_found: List[Tuple[int, int]] = []

    def run(self) -> None:
        """Executa a Fase 1 e a Fase 2 do Problema 2."""
        # --- FASE 1: EXPLORAÇÃO ---
        self._explore()

        # --- FASE 2: LIMPEZA ---
        if self.dirty_cells_found:
            self._clean()

    def _explore(self) -> None:
        """Move o agente cobrindo o mapa até observar todas as células."""
        total_cells = self.env.height * self.env.width
        direction = 1

        # Atualiza percepção na posição inicial
        self._update_sensors()

        for r in range(self.env.height):
            if len(self.observed_cells) == total_cells:
                break  # Encerra exploração se todas as células foram observadas

            cols = range(self.env.width) if direction == 1 else range(self.env.width - 1, -1, -1)

            for c in cols:
                if len(self.observed_cells) == total_cells:
                    break

                target = (r, c)
                if self.current_pos != target:
                    self._move_to(target)

            direction *= -1

    def _clean(self) -> None:
        """Executa a rota de limpeza das células sujas com base na estratégia."""
        if self.strategy == "order":
            # Ordem em que foram encontradas
            targets = list(self.dirty_cells_found)
            for target in targets:
                self._move_to(target)
                if self.env.is_dirty(self.current_pos):
                    self.env.vacuum(self.current_pos)

        elif self.strategy == "nearest":
            # Célula suja mais próxima (Manhattan Distance)
            remaining = list(self.dirty_cells_found)
            while remaining:
                # Encontra a célula mais próxima
                nearest = min(
                    remaining,
                    key=lambda pos: abs(pos[0] - self.current_pos[0]) + abs(pos[1] - self.current_pos[1])
                )
                remaining.remove(nearest)
                self._move_to(nearest)
                if self.env.is_dirty(self.current_pos):
                    self.env.vacuum(self.current_pos)

    def _update_sensors(self) -> None:
        """Atualiza a visão do agente com base em SIGHT-RANGE."""
        r_c, c_c = self.current_pos
        self.visited_cells.add(self.current_pos)

        for r in range(r_c - self.sight_range, r_c + self.sight_range + 1):
            for c in range(c_c - self.sight_range, c_c + self.sight_range + 1):
                if 0 <= r < self.env.height and 0 <= c < self.env.width:
                    pos = (r, c)
                    self.observed_cells.add(pos)
                    
                    # Guarda células sujas detectadas
                    if self.env.is_dirty(pos) and pos not in self.dirty_cells_found:
                        self.dirty_cells_found.append(pos)

    def _move_to(self, destination: Tuple[int, int]) -> None:
        """Navega ortogonalmente e atualiza sensores a cada movimento."""
        r_curr, c_curr = self.current_pos
        r_dest, c_dest = destination

        while r_curr != r_dest:
            next_r = r_curr + (1 if r_dest > r_curr else -1)
            next_pos = (next_r, c_curr)
            if self.env.move_agent(self.current_pos, next_pos):
                self.current_pos = next_pos
                r_curr = next_r
                self._update_sensors()

        while c_curr != c_dest:
            next_c = c_curr + (1 if c_dest > c_curr else -1)
            next_pos = (r_curr, next_c)
            if self.env.move_agent(self.current_pos, next_pos):
                self.current_pos = next_pos
                c_curr = next_c
                self._update_sensors()