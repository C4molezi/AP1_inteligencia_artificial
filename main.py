#!/usr/bin/env python3

import sys
import parser as config_parser
from environment import Environment_
from zig_zag_agent import ZigZagAgent


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <ARQUIVO-DE-CONFIGURACAO.txt>")
        sys.exit(-1)

    # Carrega a configuração usando o parser fornecido
    config = config_parser.load_config(sys.argv[1])

    # Inicializa o Ambiente e o Agente
    env = Environment_(config)
    agent = ZigZagAgent(env, config.start)

    # Executa a simulação do Problema 1
    agent.run()

    # Exibe as métricas de desempenho obtidas
    env.metrics.report()


if __name__ == "__main__":
    main()