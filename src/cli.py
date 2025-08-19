"""
Interface de linha de comando para o Sales Analyzer
"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from pathlib import Path
import sys
import os
from typing import Optional

# Adicionar src ao path para imports
sys.path.append(str(Path(__file__).parent))

from data_loader import SalesDataLoader
from ai_agent import SalesAnalysisAgent
from loguru import logger

# Configurar console
console = Console()
app = typer.Typer(help="🤖 Sales Analyzer - Analisador de Dados com Agentes de IA")

# Configurar logging
logger.remove()
logger.add(
    "logs/sales_analyzer.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)


class SalesAnalyzerCLI:
    """Classe principal da interface CLI"""
    
    def __init__(self):
        self.data_loader: Optional[SalesDataLoader] = None
        self.agent: Optional[SalesAnalysisAgent] = None
        self.data_loaded = False
    
    def display_welcome(self):
        """Exibe mensagem de boas-vindas"""
        welcome_text = """
        # 🤖 Sales Analyzer
        
        **Analisador de Dados com Agentes de IA**
        
        Esta aplicação permite fazer perguntas em linguagem natural sobre dados de vendas
        e obter análises inteligentes usando agentes de IA.
        
        ## Funcionalidades:
        - 📊 Análise interativa de dados
        - 🤖 Perguntas em linguagem natural
        - 📈 Geração automática de gráficos
        - 💡 Insights inteligentes
        """
        
        console.print(Panel(Markdown(welcome_text), title="Bem-vindo", border_style="blue"))
    
    def load_data(self, data_path: str):
        """Carrega os dados de vendas"""
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Carregando dados...", total=None)
                
                self.data_loader = SalesDataLoader(data_path)
                df = self.data_loader.load_data()
                
                progress.update(task, description="Configurando agente de IA...")
                self.agent = SalesAnalysisAgent(df)
                
                self.data_loaded = True
                
            # Exibir resumo dos dados
            self.display_data_summary()
            
        except Exception as e:
            console.print(f"❌ Erro ao carregar dados: {e}", style="red")
            raise typer.Exit(1)
    
    def display_data_summary(self):
        """Exibe resumo dos dados carregados"""
        if not self.data_loaded:
            return
            
        summary = self.data_loader.get_summary()
        metadata = summary['metadata']
        
        # Criar tabela com informações
        table = Table(title="📊 Resumo dos Dados", show_header=True, header_style="bold magenta")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="green")
        
        table.add_row("Total de Registros", f"{metadata['total_records']:,}")
        table.add_row("Produtos Únicos", f"{metadata['unique_counts']['products']:,}")
        table.add_row("Locais", f"{metadata['unique_counts']['locations']:,}")
        table.add_row("Período", f"{metadata['date_range']['start'].strftime('%d/%m/%Y')} - {metadata['date_range']['end'].strftime('%d/%m/%Y')}")
        table.add_row("Receita Total", f"R$ {metadata['summary_stats']['total_revenue']:,.2f}")
        table.add_row("Preço Médio", f"R$ {metadata['summary_stats']['avg_price']:.2f}")
        
        console.print(table)
    
    def interactive_mode(self):
        """Modo interativo de perguntas e respostas"""
        if not self.data_loaded:
            console.print("❌ Dados não carregados!", style="red")
            return
            
        console.print("\n🤖 Modo Interativo Ativado!")
        console.print("Digite suas perguntas sobre os dados de vendas.")
        console.print("Digite 'sair' para encerrar, 'ajuda' para ver exemplos.\n")
        
        while True:
            try:
                question = Prompt.ask("\n[bold blue]Sua pergunta")
                
                if question.lower() in ['sair', 'exit', 'quit']:
                    console.print("👋 Até logo!", style="green")
                    break
                
                if question.lower() in ['ajuda', 'help']:
                    self.show_help()
                    continue
                
                if question.lower() == 'historico':
                    self.show_history()
                    continue
                
                if question.lower() == 'graficos':
                    self.generate_charts_menu()
                    continue
                
                # Processar pergunta
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console
                ) as progress:
                    task = progress.add_task("Analisando...", total=None)
                    response = self.agent.ask(question)
                
                # Exibir resposta
                self.display_response(response)
                
            except KeyboardInterrupt:
                console.print("\n👋 Até logo!", style="green")
                break
            except Exception as e:
                console.print(f"❌ Erro: {e}", style="red")
    
    def display_response(self, response: dict):
        """Exibe resposta do agente"""
        if response.get('error'):
            console.print(Panel(response['answer'], title="❌ Erro", border_style="red"))
        else:
            console.print(Panel(response['answer'], title="🤖 Resposta", border_style="green"))
            
            # Exibir informações adicionais se disponíveis
            if 'tokens_used' in response:
                console.print(f"💡 Tokens utilizados: {response['tokens_used']}", style="dim")
    
    def show_help(self):
        """Exibe exemplos de perguntas"""
        help_text = """
        ## 💡 Exemplos de Perguntas:
        
        **Análises Básicas:**
        - Qual produto foi mais vendido?
        - Qual local teve maior volume de vendas?
        - Qual foi o total de vendas?
        
        **Análises Comparativas:**
        - Qual a diferença entre quantidade planejada e realizada?
        - Compare as vendas entre os locais
        - Quais produtos tiveram melhor performance?
        
        **Análises Temporais:**
        - Como foram as vendas por mês?
        - Qual mês teve melhor performance?
        - Mostre a evolução das vendas
        
        **Comandos Especiais:**
        - `historico` - Ver histórico de perguntas
        - `graficos` - Gerar gráficos
        - `ajuda` - Mostrar esta ajuda
        - `sair` - Encerrar aplicação
        """
        
        console.print(Panel(Markdown(help_text), title="Ajuda", border_style="yellow"))
    
    def show_history(self):
        """Exibe histórico de conversas"""
        if not self.agent:
            return
            
        history = self.agent.get_conversation_history()
        
        if not history:
            console.print("📝 Nenhuma conversa no histórico", style="yellow")
            return
        
        console.print("\n📝 Histórico de Conversas:")
        
        for i, entry in enumerate(history[-10:], 1):  # Últimas 10 entradas
            if entry['type'] == 'question':
                console.print(f"\n{i}. [bold blue]P:[/bold blue] {entry['content']}")
            else:
                answer = entry['content']['answer'][:100] + "..." if len(entry['content']['answer']) > 100 else entry['content']['answer']
                console.print(f"   [bold green]R:[/bold green] {answer}")
    
    def generate_charts_menu(self):
        """Menu para geração de gráficos"""
        if not self.agent:
            return
            
        console.print("\n📈 Gráficos Disponíveis:")
        
        options = [
            ("1", "Vendas por mês"),
            ("2", "Top 10 produtos"),
            ("3", "Vendas por local"),
            ("4", "Planejado vs Real"),
            ("0", "Voltar")
        ]
        
        for key, desc in options:
            console.print(f"  {key}. {desc}")
        
        choice = Prompt.ask("\nEscolha uma opção", choices=[opt[0] for opt in options])
        
        if choice == "0":
            return
        
        chart_types = {
            "1": "sales_by_month",
            "2": "top_products",
            "3": "sales_by_location",
            "4": "planned_vs_actual"
        }
        
        if choice in chart_types:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Gerando gráfico...", total=None)
                chart_path = self.agent.generate_chart(chart_types[choice])
            
            if chart_path:
                console.print(f"✅ Gráfico gerado: {chart_path}", style="green")
            else:
                console.print("❌ Erro ao gerar gráfico", style="red")


# Instância global da CLI
cli = SalesAnalyzerCLI()


@app.command()
def run(
    data_path: str = typer.Argument(
        "data/sales.csv",
        help="Caminho para o arquivo CSV de dados de vendas"
    ),
    interactive: bool = typer.Option(
        True,
        "--interactive/--no-interactive",
        help="Executar em modo interativo"
    )
):
    """
    🚀 Executa o Sales Analyzer
    """
    try:
        # Exibir boas-vindas
        cli.display_welcome()
        
        # Verificar se arquivo existe
        if not Path(data_path).exists():
            console.print(f"❌ Arquivo não encontrado: {data_path}", style="red")
            raise typer.Exit(1)
        
        # Carregar dados
        cli.load_data(data_path)
        
        # Modo interativo
        if interactive:
            cli.interactive_mode()
        
    except Exception as e:
        console.print(f"❌ Erro fatal: {e}", style="red")
        raise typer.Exit(1)


@app.command()
def analyze(
    question: str = typer.Argument(..., help="Pergunta para análise"),
    data_path: str = typer.Option(
        "data/sales.csv",
        help="Caminho para o arquivo CSV"
    )
):
    """
    🔍 Faz uma pergunta específica sobre os dados
    """
    try:
        cli.load_data(data_path)
        response = cli.agent.ask(question)
        cli.display_response(response)
        
    except Exception as e:
        console.print(f"❌ Erro: {e}", style="red")
        raise typer.Exit(1)


@app.command()
def summary(
    data_path: str = typer.Option(
        "data/sales.csv",
        help="Caminho para o arquivo CSV"
    )
):
    """
    📊 Exibe resumo dos dados
    """
    try:
        cli.load_data(data_path)
        
    except Exception as e:
        console.print(f"❌ Erro: {e}", style="red")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()

