#!/bin/bash
# Script para build da aplicação Sales Analyzer

set -e

echo "🐳 Building Sales Analyzer Docker image..."

# Verificar se Docker está disponível
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Instale o Docker primeiro."
    exit 1
fi

# Build da imagem com network host para evitar problemas de iptables
echo "📡 Usando network host para evitar problemas de rede..."
sudo docker build --network=host -t sales-analyzer:latest .

echo "✅ Build concluído com sucesso!"
echo "Para executar: ./scripts/run.sh"

