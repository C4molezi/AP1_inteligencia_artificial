# main.py
import sys
import parser as config_parser
from environment import Environment_
from advanced_agent import AdvancedAgent

def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <ARQUIVO-DE-CONFIGURACAO.txt> [ESTRATEGIA]")
        print("Estratégias: nearest (padrão), order, coords")
        sys.exit(-1)

    strategy = sys.argv[2] if len(sys.argv) > 2 else "nearest"

    config = config_parser.load_config(sys.argv[1])
    env = Environment_(config)

    agent = AdvancedAgent(
        env=env,
        start_pos=config.start,
        sight_range=config.sight_range,
        strategy=strategy
    )

    agent.run()

    print(f"Estratégia: {strategy}")
    env.metrics.report()


if __name__ == "__main__":
    main()