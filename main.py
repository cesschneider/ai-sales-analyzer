#!/usr/bin/env python3
"""
Sales Analyzer - Analisador de Dados com Agentes de IA

Aplicação principal para análise interativa de dados de vendas
usando agentes de IA baseados em LangChain.

Autor: AI Engineer Challenge
Versão: 1.0.0
"""

import sys
import os
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Importar CLI
from src.cli import app

if __name__ == "__main__":
    app()

