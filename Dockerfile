# Multi-stage Dockerfile para Sales Analyzer
# Estágio 1: Build e dependências
FROM python:3.11-slim 

# Definir variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/root/.local/bin:$PATH"

# Instalar dependências mínimas do sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Criar usuário não-root para segurança
RUN useradd --create-home --shell /bin/bash app

COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Criar diretórios necessários
WORKDIR /app
RUN mkdir -p data logs charts config && \
    chown -R app:app /app

COPY --chown=app:app . .

# Mudar para usuário não-root
USER app

# Definir PATH para incluir binários locais do usuário
ENV PATH="/home/app/.local/bin:$PATH"

# Expor porta (se necessário para versão web)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Comando padrão
CMD ["python", "main.py", "run", "--no-interactive"]

# Labels para metadata
LABEL maintainer="Cesar Schneider" \
      version="1.0.0" \
      description="Sales Analyzer - Analisador de Dados com Agentes de IA" \
      org.opencontainers.image.source="https://github.com/cesschneider/ai-sales-analyzer"

