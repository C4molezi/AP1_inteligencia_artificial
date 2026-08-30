# environment.py
from typing import Tuple, List
import random
from metrics_tracker import MetricsTracker
import parser as config_parser

class Environment_:
    """Gerencia o estado do mapa e executa as ações enviadas pelo agente."""
    def __init__(self, config: config_parser.Config):
        self.config = config
        self.map: List[List[int]] = [list(row) for row in config.map]
        self.height: int = len(self.map)
        self.width: int = len(self.map[0]) if self.height > 0 else 0
        
        initial_dirt = sum(row.count(1) for row in self.map)
        self.metrics = MetricsTracker(initial_dirt)
        
        self.battery: float = 100.0
        self.charge_per_movement: float = config.charge_per_movement
        self.charge_per_vacuum: float = config.charge_per_vacuum
        self.power_station_loc: Tuple[int, int] = config.power_station_loc
        self.cell_dirt_prob: float = config.cell_dirt_prob
        self.max_steps: int | None = config.max_steps
        
        # Inicializa a semente aleatória para reprodutibilidade
        if config.random_seed is not None:
            random.seed(config.random_seed)

    def is_dirty(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        return self.map[r][c] == 1

    def is_obstacle(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        return self.map[r][c] == 9

    def is_valid_cell(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        return 0 <= r < self.height and 0 <= c < self.width and not self.is_obstacle(pos)

    def is_max_steps_reached(self) -> bool:
        if self.max_steps is not None and self.metrics.total_actions >= self.max_steps:
            return True
        return False

    def vacuum(self, pos: Tuple[int, int]) -> bool:
        if self.is_max_steps_reached():
            return False

        if self.battery < self.charge_per_vacuum:
            return False  # Bateria insuficiente

        self.battery -= self.charge_per_vacuum
        self.metrics.vacuum_actions += 1

        r, c = pos
        if self.map[r][c] == 1:
            self.map[r][c] = 0
            self.metrics.cleaned_dirt += 1
            self.metrics.battery_remaining = self.battery
            return True

        self.metrics.battery_remaining = self.battery
        return False

    def move_agent(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        if self.is_max_steps_reached():
            return False

        if not self.is_valid_cell(to_pos):
            return False  # Movimento inválido ou obstáculo

        if self.battery < self.charge_per_movement:
            return False  # Bateria insuficiente

        self.battery -= self.charge_per_movement
        self.metrics.movements += 1
        self.metrics.battery_remaining = self.battery

        # Estocasticidade (Problema 4): sorteia se uma nova célula se torna suja após o movimento
        self._trigger_stochastic_dirt()

        return True

    def recharge(self, pos: Tuple[int, int]) -> bool:
        if self.is_max_steps_reached():
            return False

        if pos == self.power_station_loc:
            self.battery = 100.0
            self.metrics.recharge_actions += 1
            self.metrics.battery_remaining = self.battery
            return True
        return False

    def _trigger_stochastic_dirt(self) -> None:
        """Sorteia a criação de nova sujeira com probabilidade cell_dirt_prob."""
        if self.cell_dirt_prob > 0.0:
            if random.random() < self.cell_dirt_prob:
                clean_cells = [
                    (r, c)
                    for r in range(self.height)
                    for c in range(self.width)
                    if self.map[r][c] == 0
                ]
                if clean_cells:
                    chosen = random.choice(clean_cells)
                    self.map[chosen[0]][chosen[1]] = 1
                    self.metrics.initial_dirt += 1  # Incrementa contagem inicial para manter a métrica