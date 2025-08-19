"""
Módulo do agente de IA para análise de dados de vendas
"""

import os
import pandas as pd
from typing import Any, Dict, List, Optional
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain_openai import ChatOpenAI
from langchain.agents.agent_types import AgentType
from langchain_community.callbacks.manager import get_openai_callback
from loguru import logger
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


class SalesAnalysisAgent:
    """Agente de IA especializado em análise de dados de vendas"""
    
    def __init__(self, dataframe: pd.DataFrame, model_name: str = "gpt-3.5-turbo"):
        """
        Inicializa o agente de análise
        
        Args:
            dataframe: DataFrame com dados de vendas
            model_name: Nome do modelo OpenAI a usar
        """
        self.df = dataframe
        self.model_name = model_name
        self.llm = None
        self.agent = None
        self.conversation_history = []
        self.charts_dir = Path("charts")
        self.charts_dir.mkdir(exist_ok=True)
        
        self._setup_agent()
    
    def _setup_agent(self):
        """Configura o agente LangChain"""
        try:
            # Verificar se a API key está configurada
            if not os.getenv("OPENAI_API_KEY"):
                logger.warning("OPENAI_API_KEY não encontrada. Usando modo simulado.")
                self._setup_mock_agent()
                return
            
            # Configurar LLM
            self.llm = ChatOpenAI(
                model=self.model_name,
                temperature=0.1,
                max_tokens=2000
            )
            
            # Criar agente pandas
            self.agent = create_pandas_dataframe_agent(
                llm=self.llm,
                df=self.df,
                verbose=True,
                agent_type=AgentType.OPENAI_FUNCTIONS,
                allow_dangerous_code=True,
                return_intermediate_steps=True
            )
            
            logger.success("Agente de IA configurado com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao configurar agente: {e}")
            self._setup_mock_agent()
    
    def _setup_mock_agent(self):
        """Configura agente simulado para demonstração"""
        logger.info("Configurando agente simulado para demonstração")
        self.agent = None
    
    def ask(self, question: str) -> Dict[str, Any]:
        """
        Faz uma pergunta ao agente
        
        Args:
            question: Pergunta em linguagem natural
            
        Returns:
            Dicionário com resposta e metadata
        """
        logger.info(f"Pergunta recebida: {question}")
        
        # Adicionar à história
        self.conversation_history.append({
            'type': 'question',
            'content': question,
            'timestamp': pd.Timestamp.now()
        })
        
        try:
            if self.agent is None:
                # Modo simulado - análise básica
                response = self._mock_analysis(question)
            else:
                # Usar agente real
                with get_openai_callback() as cb:
                    result = self.agent.run(question)
                    response = {
                        'answer': result,
                        'tokens_used': cb.total_tokens,
                        'cost': cb.total_cost
                    }
            
            # Adicionar resposta à história
            self.conversation_history.append({
                'type': 'answer',
                'content': response,
                'timestamp': pd.Timestamp.now()
            })
            
            logger.success("Pergunta processada com sucesso")
            return response
            
        except Exception as e:
            logger.error(f"Erro ao processar pergunta: {e}")
            return {
                'answer': f"Desculpe, ocorreu um erro ao processar sua pergunta: {str(e)}",
                'error': True
            }
    
    def _mock_analysis(self, question: str) -> Dict[str, Any]:
        """
        Análise simulada para demonstração
        
        Args:
            question: Pergunta do usuário
            
        Returns:
            Resposta simulada
        """
        question_lower = question.lower()
        
        # Análises pré-definidas baseadas em palavras-chave
        if any(word in question_lower for word in ['produto', 'vendido', 'mais']):
            top_product = self.df.groupby('product_id')['revenue'].sum().idxmax()
            total_revenue = self.df.groupby('product_id')['revenue'].sum().max()
            return {
                'answer': f"O produto mais vendido (por receita) é {top_product} com receita total de R$ {total_revenue:,.2f}",
                'analysis_type': 'top_product',
                'data': {'product': top_product, 'revenue': total_revenue}
            }
        
        elif any(word in question_lower for word in ['local', 'loja', 'armazém']):
            top_location = self.df.groupby('local')['revenue'].sum().idxmax()
            total_revenue = self.df.groupby('local')['revenue'].sum().max()
            return {
                'answer': f"O local com maior volume de vendas é {top_location} com receita total de R$ {total_revenue:,.2f}",
                'analysis_type': 'top_location',
                'data': {'location': top_location, 'revenue': total_revenue}
            }
        
        elif any(word in question_lower for word in ['total', 'vendas', 'receita']):
            total_revenue = self.df['revenue'].sum()
            total_quantity = self.df['actual_quantity'].sum()
            return {
                'answer': f"Total de vendas: R$ {total_revenue:,.2f} com {total_quantity:,} unidades vendidas",
                'analysis_type': 'total_sales',
                'data': {'total_revenue': total_revenue, 'total_quantity': total_quantity}
            }
        
        elif any(word in question_lower for word in ['diferença', 'planejado', 'real']):
            avg_qty_diff = self.df['quantity_diff'].mean()
            over_planned_pct = (self.df['quantity_diff'] > 0).mean() * 100
            return {
                'answer': f"Diferença média entre quantidade planejada e real: {avg_qty_diff:.2f} unidades. {over_planned_pct:.1f}% das vendas superaram o planejado.",
                'analysis_type': 'planned_vs_actual',
                'data': {'avg_diff': avg_qty_diff, 'over_planned_pct': over_planned_pct}
            }
        
        elif any(word in question_lower for word in ['mês', 'mensal', 'período']):
            monthly_sales = self.df.groupby('month')['revenue'].sum()
            best_month = monthly_sales.idxmax()
            best_revenue = monthly_sales.max()
            return {
                'answer': f"O melhor mês foi {best_month} com receita de R$ {best_revenue:,.2f}",
                'analysis_type': 'monthly_analysis',
                'data': {'best_month': best_month, 'revenue': best_revenue}
            }
        
        else:
            # Análise geral
            summary = self._get_general_summary()
            return {
                'answer': summary,
                'analysis_type': 'general_summary'
            }
    
    def _get_general_summary(self) -> str:
        """Retorna resumo geral dos dados"""
        total_revenue = self.df['revenue'].sum()
        total_products = self.df['product_id'].nunique()
        total_locations = self.df['local'].nunique()
        avg_price = self.df['actual_price'].mean()
        
        return f"""
        Resumo Geral dos Dados de Vendas:
        
        • Total de receita: R$ {total_revenue:,.2f}
        • Produtos únicos: {total_products:,}
        • Locais de venda: {total_locations}
        • Preço médio: R$ {avg_price:.2f}
        • Período: {self.df['date'].min().strftime('%d/%m/%Y')} a {self.df['date'].max().strftime('%d/%m/%Y')}
        
        Para análises mais específicas, faça perguntas como:
        - "Qual produto foi mais vendido?"
        - "Qual local teve maior volume de vendas?"
        - "Como foram as vendas por mês?"
        - "Qual a diferença entre planejado e realizado?"
        """
    
    def generate_chart(self, chart_type: str, **kwargs) -> Optional[str]:
        """
        Gera gráfico baseado nos dados
        
        Args:
            chart_type: Tipo de gráfico ('sales_by_month', 'top_products', etc.)
            **kwargs: Parâmetros adicionais
            
        Returns:
            Caminho para o arquivo do gráfico gerado
        """
        try:
            if chart_type == 'sales_by_month':
                return self._chart_sales_by_month()
            elif chart_type == 'top_products':
                return self._chart_top_products(kwargs.get('n', 10))
            elif chart_type == 'sales_by_location':
                return self._chart_sales_by_location()
            elif chart_type == 'planned_vs_actual':
                return self._chart_planned_vs_actual()
            else:
                logger.warning(f"Tipo de gráfico não reconhecido: {chart_type}")
                return None
                
        except Exception as e:
            logger.error(f"Erro ao gerar gráfico: {e}")
            return None
    
    def _chart_sales_by_month(self) -> str:
        """Gera gráfico de vendas por mês"""
        monthly_data = self.df.groupby('month').agg({
            'revenue': 'sum',
            'actual_quantity': 'sum'
        }).reset_index()
        
        fig = px.line(
            monthly_data, 
            x='month', 
            y='revenue',
            title='Receita por Mês',
            labels={'month': 'Mês', 'revenue': 'Receita (R$)'}
        )
        
        chart_path = self.charts_dir / 'sales_by_month.html'
        fig.write_html(str(chart_path))
        return str(chart_path)
    
    def _chart_top_products(self, n: int = 10) -> str:
        """Gera gráfico dos top produtos"""
        top_products = (self.df.groupby('product_id')['revenue']
                       .sum()
                       .sort_values(ascending=False)
                       .head(n)
                       .reset_index())
        
        fig = px.bar(
            top_products,
            x='product_id',
            y='revenue',
            title=f'Top {n} Produtos por Receita',
            labels={'product_id': 'Produto', 'revenue': 'Receita (R$)'}
        )
        
        chart_path = self.charts_dir / f'top_{n}_products.html'
        fig.write_html(str(chart_path))
        return str(chart_path)
    
    def _chart_sales_by_location(self) -> str:
        """Gera gráfico de vendas por local"""
        location_data = self.df.groupby('local').agg({
            'revenue': 'sum',
            'actual_quantity': 'sum'
        }).reset_index()
        
        fig = px.pie(
            location_data,
            values='revenue',
            names='local',
            title='Distribuição de Receita por Local'
        )
        
        chart_path = self.charts_dir / 'sales_by_location.html'
        fig.write_html(str(chart_path))
        return str(chart_path)
    
    def _chart_planned_vs_actual(self) -> str:
        """Gera gráfico comparando planejado vs real"""
        comparison_data = self.df.groupby('month').agg({
            'planned_quantity': 'sum',
            'actual_quantity': 'sum'
        }).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=comparison_data['month'],
            y=comparison_data['planned_quantity'],
            mode='lines+markers',
            name='Planejado'
        ))
        fig.add_trace(go.Scatter(
            x=comparison_data['month'],
            y=comparison_data['actual_quantity'],
            mode='lines+markers',
            name='Real'
        ))
        
        fig.update_layout(
            title='Quantidade Planejada vs Real por Mês',
            xaxis_title='Mês',
            yaxis_title='Quantidade'
        )
        
        chart_path = self.charts_dir / 'planned_vs_actual.html'
        fig.write_html(str(chart_path))
        return str(chart_path)
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Retorna histórico da conversa"""
        return self.conversation_history.copy()
    
    def clear_history(self):
        """Limpa histórico da conversa"""
        self.conversation_history.clear()
        logger.info("Histórico de conversa limpo")
    
    def get_available_analyses(self) -> List[str]:
        """Retorna lista de análises disponíveis"""
        return [
            "Produto mais vendido",
            "Local com maior volume",
            "Total de vendas",
            "Diferença planejado vs real",
            "Análise mensal",
            "Top produtos por receita",
            "Distribuição por local",
            "Tendências temporais"
        ]

