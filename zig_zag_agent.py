from environment import Environment_
from typing import Tuple

class ZigZagAgent:
    """Agente reativo simples que varre o ambiente em zigue-zague."""
    def __init__(self, env: Environment_, start_pos: Tuple[int, int]):
        self.env = env
        self.current_pos = start_pos

    def run(self) -> None:
        """Executa a rotina completa de varredura do mapa."""
        # Se o agente não iniciar em (0,0), realiza o deslocamento até a posição inicial de varredura
        if self.current_pos != (0, 0):
            self._move_to((0, 0))

        direction = 1  # 1 = Esquerda para Direita, -1 = Direita para Esquerda

        for r in range(self.env.height):
            cols = range(self.env.width) if direction == 1 else range(self.env.width - 1, -1, -1)
            
            for c in cols:
                target_pos = (r, c)
                
                # Move até a célula desejada (caso ainda não esteja nela)
                if self.current_pos != target_pos:
                    self._move_to(target_pos)

                # Se a célula atual estiver suja, limpa antes de continuar
                if self.env.is_dirty(self.current_pos):
                    self.env.vacuum(self.current_pos)

            # Inverte a direção horizontal ao final da linha
            direction *= -1

    def _move_to(self, destination: Tuple[int, int]) -> None:
        """Navega célula por célula ortogonalmente até o destino.

        Este agente simples (Problema 1) não faz desvio de obstáculos nem
        planejamento de rota — ele assume um caminho reto em linha/coluna,
        como especificado para a varredura em zigue-zague. Caso um movimento
        seja recusado pelo ambiente (célula inválida, obstáculo ou limite de
        passos/bateria atingido), a navegação para nesse eixo em vez de
        insistir indefinidamente no mesmo passo, o que evitaria travar o
        agente em loop infinito.
        """
        r_curr, c_curr = self.current_pos
        r_dest, c_dest = destination

        # Ajusta a linha (Cima / Baixo)
        while r_curr != r_dest:
            next_r = r_curr + (1 if r_dest > r_curr else -1)
            next_pos = (next_r, c_curr)
            if self.env.move_agent(self.current_pos, next_pos):
                self.current_pos = next_pos
                r_curr = next_r
            else:
                break  # movimento bloqueado: evita loop infinito neste eixo

        # Ajusta a coluna (Esquerda / Direita)
        while c_curr != c_dest:
            next_c = c_curr + (1 if c_dest > c_curr else -1)
            next_pos = (r_curr, next_c)
            if self.env.move_agent(self.current_pos, next_pos):
                self.current_pos = next_pos
                c_curr = next_c
            else:
                break  # movimento bloqueado: evita loop infinito neste eixo

    