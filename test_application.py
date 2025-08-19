#!/usr/bin/env python3
"""
Script de testes para validar a aplicação Sales Analyzer
"""

import sys
import os
from pathlib import Path
import time

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.data_loader import SalesDataLoader
from src.ai_agent import SalesAnalysisAgent
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

def test_data_loading():
    """Testa carregamento de dados"""
    console.print("\n🔍 Testando carregamento de dados...")
    
    try:
        loader = SalesDataLoader("data/sales.csv")
        df = loader.load_data()
        
        # Validações básicas
        assert len(df) > 0, "DataFrame vazio"
        assert 'product_id' in df.columns, "Coluna product_id não encontrada"
        assert 'revenue' in df.columns, "Coluna revenue não foi criada"
        
        console.print("✅ Carregamento de dados: PASSOU", style="green")
        return True
        
    except Exception as e:
        console.print(f"❌ Carregamento de dados: FALHOU - {e}", style="red")
        return False

def test_agent_initialization():
    """Testa inicialização do agente"""
    console.print("\n🤖 Testando inicialização do agente...")
    
    try:
        loader = SalesDataLoader("data/sales.csv")
        df = loader.load_data()
        agent = SalesAnalysisAgent(df)
        
        assert agent.df is not None, "DataFrame não carregado no agente"
        assert hasattr(agent, 'ask'), "Método ask não encontrado"
        
        console.print("✅ Inicialização do agente: PASSOU", style="green")
        return True, agent
        
    except Exception as e:
        console.print(f"❌ Inicialização do agente: FALHOU - {e}", style="red")
        return False, None

def test_basic_questions(agent):
    """Testa perguntas básicas"""
    console.print("\n❓ Testando perguntas básicas...")
    
    questions = [
        "Qual produto foi mais vendido?",
        "Qual local teve maior volume de vendas?",
        "Qual foi o total de vendas?",
        "Qual a diferença entre planejado e realizado?",
        "Como foram as vendas por mês?"
    ]
    
    results = []
    
    for question in questions:
        try:
            console.print(f"  Pergunta: {question}")
            response = agent.ask(question)
            
            # Validar resposta
            assert 'answer' in response, "Resposta não contém campo 'answer'"
            assert len(response['answer']) > 0, "Resposta vazia"
            
            results.append({
                'question': question,
                'status': 'PASSOU',
                'answer_length': len(response['answer'])
            })
            
            console.print(f"    ✅ Resposta recebida ({len(response['answer'])} chars)", style="green")
            
        except Exception as e:
            results.append({
                'question': question,
                'status': 'FALHOU',
                'error': str(e)
            })
            console.print(f"    ❌ Erro: {e}", style="red")
    
    return results

def test_chart_generation(agent):
    """Testa geração de gráficos"""
    console.print("\n📊 Testando geração de gráficos...")
    
    chart_types = [
        'sales_by_month',
        'top_products',
        'sales_by_location',
        'planned_vs_actual'
    ]
    
    results = []
    
    for chart_type in chart_types:
        try:
            console.print(f"  Gerando: {chart_type}")
            chart_path = agent.generate_chart(chart_type)
            
            if chart_path and Path(chart_path).exists():
                results.append({
                    'chart_type': chart_type,
                    'status': 'PASSOU',
                    'path': chart_path
                })
                console.print(f"    ✅ Gráfico gerado: {chart_path}", style="green")
            else:
                results.append({
                    'chart_type': chart_type,
                    'status': 'FALHOU',
                    'error': 'Arquivo não criado'
                })
                console.print(f"    ❌ Arquivo não criado", style="red")
                
        except Exception as e:
            results.append({
                'chart_type': chart_type,
                'status': 'FALHOU',
                'error': str(e)
            })
            console.print(f"    ❌ Erro: {e}", style="red")
    
    return results

def test_performance():
    """Testa performance básica"""
    console.print("\n⚡ Testando performance...")
    
    try:
        # Teste de carregamento
        start_time = time.time()
        loader = SalesDataLoader("data/sales.csv")
        df = loader.load_data()
        load_time = time.time() - start_time
        
        # Teste de inicialização do agente
        start_time = time.time()
        agent = SalesAnalysisAgent(df)
        init_time = time.time() - start_time
        
        # Teste de pergunta simples
        start_time = time.time()
        response = agent.ask("Qual foi o total de vendas?")
        query_time = time.time() - start_time
        
        results = {
            'load_time': load_time,
            'init_time': init_time,
            'query_time': query_time,
            'total_time': load_time + init_time + query_time
        }
        
        console.print(f"  ⏱️  Carregamento: {load_time:.2f}s")
        console.print(f"  ⏱️  Inicialização: {init_time:.2f}s")
        console.print(f"  ⏱️  Consulta: {query_time:.2f}s")
        console.print(f"  ⏱️  Total: {results['total_time']:.2f}s")
        
        return results
        
    except Exception as e:
        console.print(f"❌ Teste de performance falhou: {e}", style="red")
        return None

def display_test_summary(data_test, agent_test, questions_results, charts_results, performance_results):
    """Exibe resumo dos testes"""
    console.print("\n" + "="*60)
    console.print("📋 RESUMO DOS TESTES", style="bold blue")
    console.print("="*60)
    
    # Tabela de resultados
    table = Table(title="Resultados dos Testes", show_header=True, header_style="bold magenta")
    table.add_column("Categoria", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Detalhes")
    
    # Teste de dados
    table.add_row(
        "Carregamento de Dados",
        "✅ PASSOU" if data_test else "❌ FALHOU",
        "Dataset carregado com sucesso" if data_test else "Erro no carregamento"
    )
    
    # Teste de agente
    table.add_row(
        "Inicialização do Agente",
        "✅ PASSOU" if agent_test[0] else "❌ FALHOU",
        "Agente configurado" if agent_test[0] else "Erro na configuração"
    )
    
    # Teste de perguntas
    passed_questions = sum(1 for r in questions_results if r['status'] == 'PASSOU')
    total_questions = len(questions_results)
    table.add_row(
        "Perguntas Básicas",
        f"✅ {passed_questions}/{total_questions}" if passed_questions == total_questions else f"⚠️  {passed_questions}/{total_questions}",
        f"{passed_questions} de {total_questions} perguntas funcionaram"
    )
    
    # Teste de gráficos
    passed_charts = sum(1 for r in charts_results if r['status'] == 'PASSOU')
    total_charts = len(charts_results)
    table.add_row(
        "Geração de Gráficos",
        f"✅ {passed_charts}/{total_charts}" if passed_charts == total_charts else f"⚠️  {passed_charts}/{total_charts}",
        f"{passed_charts} de {total_charts} gráficos gerados"
    )
    
    # Performance
    if performance_results:
        table.add_row(
            "Performance",
            "✅ PASSOU",
            f"Tempo total: {performance_results['total_time']:.2f}s"
        )
    else:
        table.add_row(
            "Performance",
            "❌ FALHOU",
            "Erro nos testes de performance"
        )
    
    console.print(table)
    
    # Calcular score geral
    total_tests = 5  # data, agent, questions, charts, performance
    passed_tests = sum([
        data_test,
        agent_test[0],
        passed_questions == total_questions,
        passed_charts == total_charts,
        performance_results is not None
    ])
    
    score = (passed_tests / total_tests) * 100
    
    if score >= 80:
        status_style = "green"
        status_emoji = "🎉"
    elif score >= 60:
        status_style = "yellow"
        status_emoji = "⚠️"
    else:
        status_style = "red"
        status_emoji = "❌"
    
    console.print(f"\n{status_emoji} Score Geral: {score:.1f}% ({passed_tests}/{total_tests} testes passaram)", style=status_style)

def main():
    """Função principal de testes"""
    console.print(Panel("🧪 Sales Analyzer - Suite de Testes", style="bold blue"))
    
    # Verificar se arquivo de dados existe
    if not Path("data/sales.csv").exists():
        console.print("❌ Arquivo data/sales.csv não encontrado!", style="red")
        return
    
    # Executar testes
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        # Teste 1: Carregamento de dados
        task = progress.add_task("Executando testes...", total=None)
        data_test = test_data_loading()
        
        # Teste 2: Inicialização do agente
        agent_test = test_agent_initialization()
        
        if agent_test[0]:
            agent = agent_test[1]
            
            # Teste 3: Perguntas básicas
            questions_results = test_basic_questions(agent)
            
            # Teste 4: Geração de gráficos
            charts_results = test_chart_generation(agent)
            
            # Teste 5: Performance
            performance_results = test_performance()
        else:
            questions_results = []
            charts_results = []
            performance_results = None
    
    # Exibir resumo
    display_test_summary(data_test, agent_test, questions_results, charts_results, performance_results)

if __name__ == "__main__":
    main()

