from typing import Tuple, List
from metrics_tracker import MetricsTracker
import parser as config_parser

class Environment_:
    """Gerencia o estado do mapa e executa as ações enviadas pelo agente."""
    def __init__(self, config: config_parser.Config):
        # Cria uma cópia profunda da matriz para preservar o estado do mapa
        self.map: List[List[int]] = [list(row) for row in config.map]
        self.height: int = len(self.map)
        self.width: int = len(self.map[0]) if self.height > 0 else 0
        
        initial_dirt = sum(row.count(1) for row in self.map)
        self.metrics = MetricsTracker(initial_dirt)

    def is_dirty(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        return self.map[r][c] == 1

    def vacuum(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        if self.map[r][c] == 1:
            self.map[r][c] = 0
            self.metrics.vacuum_actions += 1
            self.metrics.cleaned_dirt += 1
            return True
        self.metrics.vacuum_actions += 1
        return False

    def move_agent(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        r_to, c_to = to_pos
        if 0 <= r_to < self.height and 0 <= c_to < self.width:
            self.metrics.movements += 1
            return True
        return False
