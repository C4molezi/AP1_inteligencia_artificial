# main.py
import sys
import parser as config_parser
from environment import Environment_
from zig_zag_agent import ZigZagAgent
from sensor_agent import SensorAgent
from advanced_agent import AdvancedAgent

VALID_AGENTS = ("auto", "zigzag", "sensor", "advanced")
VALID_STRATEGIES = ("nearest", "order", "coords")


def _has_obstacles(config: config_parser.Config) -> bool:
    return any(9 in row for row in config.map)


def _needs_advanced(config: config_parser.Config) -> bool:
    """Indica se a configuração exige os recursos do Problema 3/4
    (bateria, estação de recarga, obstáculos ou estocasticidade)."""
    return (
        config.charge_per_movement > 0.0
        or config.charge_per_vacuum > 0.0
        or config.cell_dirt_prob > 0.0
        or config.max_steps is not None
        or _has_obstacles(config)
    )


def _select_agent(agent_name: str, config: config_parser.Config) -> str:
    """Resolve 'auto' para o agente mais simples compatível com a
    configuração informada (zigzag < sensor < advanced)."""
    if agent_name != "auto":
        return agent_name

    if _needs_advanced(config):
        return "advanced"
    if config.sight_range > 0:
        return "sensor"
    return "zigzag"


def _build_agent(agent_name: str, env: Environment_, config: config_parser.Config, strategy: str):
    if agent_name == "zigzag":
        # Problema 1: varredura simples em zigue-zague, sem sensores/bateria.
        return ZigZagAgent(env=env, start_pos=config.start)

    if agent_name == "sensor":
        # Problema 2: exploração + limpeza guiadas por SIGHT-RANGE.
        return SensorAgent(
            env=env,
            start_pos=config.start,
            sight_range=config.sight_range,
            strategy=strategy,
        )

    if agent_name == "advanced":
        # Problemas 3 e 4: bateria, recarga, obstáculos e estocasticidade.
        return AdvancedAgent(
            env=env,
            start_pos=config.start,
            sight_range=config.sight_range,
            strategy=strategy,
        )

    raise ValueError(f"Agente desconhecido: {agent_name!r}")


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <ARQUIVO-DE-CONFIGURACAO.txt> [AGENTE] [ESTRATEGIA]")
        print(f"Agentes: {', '.join(VALID_AGENTS)} (auto = escolhido a partir do arquivo, padrão)")
        print("  zigzag   -> Problema 1 (varredura simples)")
        print("  sensor   -> Problema 2 (sensores de visão)")
        print("  advanced -> Problemas 3 e 4 (bateria, obstáculos, estocasticidade)")
        print(f"Estratégias: {', '.join(VALID_STRATEGIES)} (nearest = padrão)")
        sys.exit(-1)

    agent_name = sys.argv[2].lower() if len(sys.argv) > 2 else "auto"
    strategy = sys.argv[3] if len(sys.argv) > 3 else "nearest"

    if agent_name not in VALID_AGENTS:
        print(f"Agente inválido: {agent_name!r}. Opções: {', '.join(VALID_AGENTS)}")
        sys.exit(-1)

    if strategy not in VALID_STRATEGIES:
        print(f"Estratégia inválida: {strategy!r}. Opções: {', '.join(VALID_STRATEGIES)}")
        sys.exit(-1)

    config = config_parser.load_config(sys.argv[1])
    env = Environment_(config)

    resolved_agent = _select_agent(agent_name, config)
    agent = _build_agent(resolved_agent, env, config, strategy)

    agent.run()

    print(f"Agente: {resolved_agent}")
    if resolved_agent in ("sensor", "advanced"):
        print(f"Estratégia: {strategy}")
    env.metrics.report()


if __name__ == "__main__":
    main()
