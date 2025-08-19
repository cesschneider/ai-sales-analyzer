#!/bin/bash
# Script para executar a aplicação Sales Analyzer

set -e

echo "🚀 Executando Sales Analyzer..."

# Verificar se Docker está disponível
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Executando localmente..."
    cd "$(dirname "$0")/.."
    python3 main.py run
    exit 0
fi

# Verificar se imagem existe
if ! sudo docker image inspect sales-analyzer:latest &> /dev/null; then
    echo "📦 Imagem não encontrada. Executando build..."
    ./scripts/build.sh
fi

# Executar container com network host para evitar problemas de rede
echo "📡 Usando network host para evitar problemas de rede..."
sudo docker run -it --rm \
    --name sales-analyzer-run \
    --network=host \
    -v "$(pwd)/data:/app/data:ro" \
    -v "$(pwd)/logs:/app/logs" \
    -v "$(pwd)/charts:/app/charts" \
    -e OPENAI_API_KEY="${OPENAI_API_KEY:-}" \
    sales-analyzer:latest

echo "✅ Execução concluída!"

