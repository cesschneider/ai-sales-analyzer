"""
Configurações da aplicação Sales Analyzer
"""

import os
from pathlib import Path
from typing import Optional

# Diretórios
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
CHARTS_DIR = BASE_DIR / "charts"

# Configurações da API OpenAI
OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.1"))
OPENAI_MAX_TOKENS: int = int(os.getenv("OPENAI_MAX_TOKENS", "2000"))

# Configurações de dados
DEFAULT_DATA_FILE: str = str(DATA_DIR / "sales.csv")
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "10000"))

# Configurações de logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_ROTATION: str = os.getenv("LOG_ROTATION", "1 day")
LOG_RETENTION: str = os.getenv("LOG_RETENTION", "7 days")

# Configurações da aplicação
APP_NAME: str = "Sales Analyzer"
APP_VERSION: str = "1.0.0"
APP_DESCRIPTION: str = "Analisador de Dados com Agentes de IA"

# Criar diretórios se não existirem
for directory in [DATA_DIR, LOGS_DIR, CHARTS_DIR]:
    directory.mkdir(exist_ok=True)

# Validações
def validate_config():
    """Valida configurações essenciais"""
    if not OPENAI_API_KEY:
        print("⚠️  OPENAI_API_KEY não configurada. Modo simulado será usado.")
    
    if not Path(DEFAULT_DATA_FILE).exists():
        print(f"⚠️  Arquivo de dados padrão não encontrado: {DEFAULT_DATA_FILE}")

if __name__ == "__main__":
    validate_config()

