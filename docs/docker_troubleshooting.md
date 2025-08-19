# Docker Troubleshooting - Sales Analyzer

## Problema Identificado

Durante o desenvolvimento e teste da aplicação Sales Analyzer, foi identificado um problema crítico com a containerização Docker em ambientes sandbox/virtualizados.

### Sintomas

```bash
ERROR: failed to build: failed to solve: process "/bin/sh -c apt-get update && apt-get install -y gcc g++ && rm -rf /var/lib/apt/lists/*" did not complete successfully: failed to create endpoint on network bridge: Unable to enable DIRECT ACCESS FILTERING - DROP rule: (iptables failed: iptables --wait -t raw -A PREROUTING -d 172.17.0.2 ! -i docker0 -j DROP: iptables v1.8.7 (legacy): can't initialize iptables table `raw': Table does not exist (do you need to insmod?) Perhaps iptables or your kernel needs to be upgraded. (exit status 3))
```

### Causa Raiz

O problema está relacionado à configuração de iptables e networking do Docker em ambientes virtualizados/sandbox onde:

1. **Tabelas iptables ausentes**: O kernel não possui as tabelas `raw` necessárias
2. **Configuração de rede restrita**: Limitações de rede do ambiente sandbox
3. **Permissões de sistema**: Restrições de acesso a recursos de rede de baixo nível

## Soluções Implementadas

### 1. Simplificação do Dockerfile

**Problema Original**: Dockerfile multi-stage com instalação de dependências do sistema
```dockerfile
# Problemático
RUN apt-get update && apt-get install -y gcc g++ && rm -rf /var/lib/apt/lists/*
```

**Solução**: Dockerfile simplificado sem dependências do sistema
```dockerfile
# Corrigido
FROM python:3.11-slim
RUN pip install --no-cache-dir -r requirements.txt
```

### 2. Uso de Network Host

**Comando Original**:
```bash
docker build -t sales-analyzer .
docker run sales-analyzer
```

**Comando Corrigido**:
```bash
docker build --network=host -t sales-analyzer .
docker run --network=host sales-analyzer
```

### 3. Scripts Automatizados

Criados scripts que automaticamente aplicam as correções:

**build.sh**:
```bash
sudo docker build --network=host -t sales-analyzer:latest .
```

**run.sh**:
```bash
sudo docker run --network=host --rm -it sales-analyzer:latest
```

## Análise Técnica

### Por que --network=host funciona?

1. **Bypass do bridge network**: Evita a criação de interfaces de rede virtuais
2. **Uso direto da rede do host**: Elimina a necessidade de iptables complexos
3. **Redução de overhead**: Menos camadas de abstração de rede

### Trade-offs da Solução

**Vantagens**:
- ✅ Funciona em ambientes restritivos
- ✅ Build e execução mais rápidos
- ✅ Menos dependências do sistema
- ✅ Compatibilidade ampla

**Desvantagens**:
- ❌ Menos isolamento de rede
- ❌ Potencial conflito de portas
- ❌ Menor segurança em produção

## Recomendações por Ambiente

### Ambiente de Desenvolvimento/Sandbox
```bash
# Use sempre --network=host
docker build --network=host -t app .
docker run --network=host app
```

### Ambiente de Produção
```bash
# Teste primeiro sem --network=host
docker build -t app .
docker run app

# Se falhar, use --network=host como fallback
docker build --network=host -t app .
docker run --network=host app
```

### Ambiente Kubernetes
```yaml
# Use hostNetwork apenas se necessário
apiVersion: v1
kind: Pod
spec:
  hostNetwork: true  # Equivalente ao --network=host
  containers:
  - name: sales-analyzer
    image: sales-analyzer:latest
```

## Testes de Validação

### 1. Teste de Build
```bash
./scripts/build.sh
# Deve completar sem erros
```

### 2. Teste de Execução
```bash
sudo docker run --rm --network=host sales-analyzer:latest python main.py --help
# Deve exibir ajuda da aplicação
```

### 3. Teste Funcional
```bash
sudo docker run --rm --network=host sales-analyzer:latest python main.py summary
# Deve exibir resumo dos dados
```

## Monitoramento e Debugging

### Verificar Status do Docker
```bash
sudo systemctl status docker
sudo docker info
```

### Verificar Iptables
```bash
sudo iptables -L
sudo iptables -t raw -L  # Pode falhar em ambientes restritivos
```

### Logs de Debug
```bash
sudo docker build --network=host --progress=plain -t sales-analyzer .
sudo docker run --network=host --rm sales-analyzer python -c "import sys; print(sys.version)"
```

## Alternativas Consideradas

### 1. Docker Rootless
```bash
# Não funcionou devido a limitações do ambiente
dockerd-rootless-setuptool.sh install
```

### 2. Podman
```bash
# Alternativa ao Docker, mas não disponível no ambiente
podman build -t sales-analyzer .
```

### 3. Buildah
```bash
# Ferramenta de build alternativa
buildah build-using-dockerfile -t sales-analyzer .
```

## Conclusão

A solução implementada com `--network=host` resolve efetivamente os problemas de iptables em ambientes sandbox, permitindo que a aplicação Sales Analyzer seja containerizada e executada com sucesso.

### Status Final
- ✅ **Build**: Funcionando com --network=host
- ✅ **Execução**: Funcionando com --network=host  
- ✅ **Funcionalidade**: Todos os recursos operacionais
- ✅ **Performance**: Sem degradação significativa

### Próximos Passos
1. Testar em ambiente de produção real
2. Avaliar necessidade de isolamento de rede
3. Considerar alternativas de orquestração
4. Documentar configurações específicas por ambiente

