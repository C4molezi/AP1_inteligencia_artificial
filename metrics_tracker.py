from typing import Tuple


class MetricsTracker:
    """Registra e calcula o desempenho das ações do agente no ambiente."""
    def __init__(self, initial_dirt_count: int):
        self.movements: int = 0
        self.vacuum_actions: int = 0
        self.initial_dirt: int = initial_dirt_count
        self.cleaned_dirt: int = 0

    @property
    def total_actions(self) -> int:
        return self.movements + self.vacuum_actions

    @property
    def remaining_dirt(self) -> int:
        return self.initial_dirt - self.cleaned_dirt

    def report(self) -> None:
        """Exibe o relatório final exigido pela especificação da AP1."""
        print(f"número de movimentos realizados: {self.movements}")
        print(f"número de ações de aspiração realizadas: {self.vacuum_actions}")
        print(f"número total de ações: {self.total_actions}")
        print(f"quantidade de células inicialmente sujas: {self.initial_dirt}")
        print(f"quantidade de células efetivamente limpas: {self.cleaned_dirt}")
        print(f"quantidade de células sujas restantes: {self.remaining_dirt}")

    def move_agent(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> bool:
        r_to, c_to = to_pos
        if 0 <= r_to < self.height and 0 <= c_to < self.width:
            self.metrics.movements += 1
            return True
        return False