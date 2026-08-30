# metrics_tracker.py
from typing import Tuple

class MetricsTracker:
    """Registra e calcula o desempenho das ações do agente no ambiente."""
    def __init__(self, initial_dirt_count: int):
        self.movements: int = 0
        self.vacuum_actions: int = 0
        self.recharge_actions: int = 0
        self.initial_dirt: int = initial_dirt_count
        self.cleaned_dirt: int = 0
        self.battery_remaining: float = 100.0

    @property
    def total_actions(self) -> int:
        return self.movements + self.vacuum_actions + self.recharge_actions

    @property
    def remaining_dirt(self) -> int:
        return self.initial_dirt - self.cleaned_dirt

    def report(self) -> None:
        """Exibe o relatório final exigido pela especificação da AP1."""
        print(f"número de movimentos realizados: {self.movements}")
        print(f"número de ações de aspiração realizadas: {self.vacuum_actions}")
        print(f"número de recargas efetuadas: {self.recharge_actions}")
        print(f"número total de ações: {self.total_actions}")
        print(f"quantidade de células inicialmente sujas: {self.initial_dirt}")
        print(f"quantidade de células efetivamente limpas: {self.cleaned_dirt}")
        print(f"quantidade de células sujas restantes: {self.remaining_dirt}")
        print(f"carga restante na bateria: {self.battery_remaining:.2f}%")