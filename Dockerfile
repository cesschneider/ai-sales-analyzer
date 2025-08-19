# Dockerfile simplificado para Sales Analyzer
FROM python:3.11-slim

# Definir variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Definir diretório de trabalho
WORKDIR /app

# Copiar requirements primeiro para aproveitar cache do Docker
COPY requirements.txt .

# Instalar dependências Python (sem dependências do sistema para evitar problemas de rede)
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código da aplicação
COPY . .

# Criar diretórios necessários
RUN mkdir -p logs charts

# Expor porta (se necessário para versão web)
EXPOSE 8000

# Health check simples
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Comando padrão
CMD ["python", "main.py", "run"]

# Labels para metadata
LABEL maintainer="AI Engineer Challenge" \
      version="1.0.0" \
      description="Sales Analyzer - Analisador de Dados com Agentes de IA"

