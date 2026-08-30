# advanced_agent.py
from typing import Tuple, List, Set, Optional
from collections import deque
from zig_zag_agent import ZigZagAgent

class AdvancedAgent(ZigZagAgent):
    """Agente para os Problemas 3 e 4, com suporte a bateria, estação de recarga,
    desvio de obstáculos e estocasticidade."""

    def __init__(self, env, start_pos: Tuple[int, int], sight_range: int = 0, strategy: str = "nearest"):
        super().__init__(env, start_pos)
        self.sight_range = sight_range
        self.strategy = strategy

        self.visited_cells: Set[Tuple[int, int]] = set()
        self.observed_cells: Set[Tuple[int, int]] = set()
        self.dirty_cells_found: List[Tuple[int, int]] = []

    def run(self) -> None:
        """Executa o ciclo completo do agente respeitando limite de bateria e passos."""
        self._update_sensors()

        # FASE 1: Exploração do mapa
        self._explore()

        # FASE 2: Limpeza das células sujas
        if not self.env.is_max_steps_reached() and self.dirty_cells_found:
            self._clean()

        # Retorna à estação de recarga no final, se necessário
        if not self.env.is_max_steps_reached() and self.current_pos != self.env.power_station_loc:
            self._navigate_to(self.env.power_station_loc)

    def _find_path(self, start: Tuple[int, int], goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """Encontra o caminho mais curto de start até goal contornando obstáculos usando BFS."""
        if start == goal:
            return []

        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            curr, path = queue.popleft()
            r, c = curr

            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                neighbor = (r + dr, c + dc)
                if neighbor == goal:
                    return path[1:] + [neighbor]

                if neighbor not in visited and self.env.is_valid_cell(neighbor):
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return None  # Caminho não encontrado

    def _get_path_cost(self, start: Tuple[int, int], goal: Tuple[int, int]) -> float:
        """Calcula o consumo de bateria necessário para ir de start até goal."""
        path = self._find_path(start, goal)
        if path is None:
            return float('inf')
        return len(path) * self.env.charge_per_movement

    def _check_and_recharge_if_needed(self, next_goal: Tuple[int, int], extra_vacuum: bool = False) -> bool:
        """Verifica se a bateria é suficiente para ir até next_goal e depois retornar à recarga.
        Se não for, navega até a estação de recarga e efetua a recarga."""
        if self.env.charge_per_movement == 0.0 and self.env.charge_per_vacuum == 0.0:
            return True  # Bateria ilimitada (Problemas 1 e 2)

        cost_to_goal = self._get_path_cost(self.current_pos, next_goal)
        cost_vacuum = self.env.charge_per_vacuum if extra_vacuum else 0.0
        cost_goal_to_power = self._get_path_cost(next_goal, self.env.power_station_loc)

        total_required = cost_to_goal + cost_vacuum + cost_goal_to_power

        # Se a bateria atual não é suficiente para a viagem de ida + ação + volta
        if self.env.battery < total_required:
            # Retorna à estação de recarga
            if self.current_pos != self.env.power_station_loc:
                self._navigate_to(self.env.power_station_loc)

            # Efetua a recarga
            if self.current_pos == self.env.power_station_loc:
                self.env.recharge(self.current_pos)
            return False

        return True

    def _navigate_to(self, destination: Tuple[int, int]) -> bool:
        """Navega passo a passo até o destino contornando obstáculos e atualizando visão."""
        while self.current_pos != destination:
            if self.env.is_max_steps_reached():
                return False

            path = self._find_path(self.current_pos, destination)
            if not path:
                return False  # Impossível alcançar o destino

            next_step = path[0]

            # Move o agente um passo
            if self.env.move_agent(self.current_pos, next_step):
                self.current_pos = next_step
                self._update_sensors()
            else:
                return False

        return True

    def _update_sensors(self) -> None:
        """Atualiza a visão do agente com base em SIGHT-RANGE."""
        r_c, c_c = self.current_pos
        self.visited_cells.add(self.current_pos)

        # Se sight_range == 0, só enxerga a própria célula
        for r in range(r_c - self.sight_range, r_c + self.sight_range + 1):
            for c in range(c_c - self.sight_range, c_c + self.sight_range + 1):
                pos = (r, c)
                if 0 <= r < self.env.height and 0 <= c < self.env.width:
                    self.observed_cells.add(pos)
                    if self.env.is_dirty(pos) and pos not in self.dirty_cells_found:
                        self.dirty_cells_found.append(pos)

    def _explore(self) -> None:
        """Fase 1: Varre o mapa garantindo que todas as células válidas entrem no campo de visão."""
        total_valid_cells = sum(
            1 for r in range(self.env.height)
            for c in range(self.env.width)
            if not self.env.is_obstacle((r, c))
        )

        direction = 1
        for r in range(self.env.height):
            if len(self.observed_cells) >= total_valid_cells or self.env.is_max_steps_reached():
                break

            cols = range(self.env.width) if direction == 1 else range(self.env.width - 1, -1, -1)

            for c in cols:
                if len(self.observed_cells) >= total_valid_cells or self.env.is_max_steps_reached():
                    break

                target = (r, c)
                if self.env.is_obstacle(target):
                    continue

                if self.current_pos != target:
                    # Verifica bateria antes de mover
                    self._check_and_recharge_if_needed(target)
                    self._navigate_to(target)

            direction *= -1

    def _clean(self) -> None:
        """Fase 2: Executa a rota de limpeza com base na estratégia selecionada."""
        remaining = list(self.dirty_cells_found)

        while remaining and not self.env.is_max_steps_reached():
            # Seleciona o próximo alvo de acordo com a estratégia
            if self.strategy == "nearest":
                target = min(
                    remaining,
                    key=lambda pos: len(self._find_path(self.current_pos, pos) or [0]*999)
                )
            elif self.strategy == "order":
                target = remaining[0]
            elif self.strategy == "coords":
                remaining.sort(key=lambda pos: (pos[0], pos[1]))
                target = remaining[0]
            else:
                target = remaining[0]

            remaining.remove(target)

            # Garante que tem bateria para ir até a sujeira, aspirar e voltar à estação
            self._check_and_recharge_if_needed(target, extra_vacuum=True)

            if self._navigate_to(target):
                if self.env.is_dirty(self.current_pos):
                    self.env.vacuum(self.current_pos)