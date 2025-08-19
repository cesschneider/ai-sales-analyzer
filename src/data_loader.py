"""
Módulo para carregamento e processamento de dados de vendas
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger
import warnings

warnings.filterwarnings('ignore')


class SalesDataLoader:
    """Carregador e processador de dados de vendas"""
    
    def __init__(self, data_path: str):
        """
        Inicializa o carregador de dados
        
        Args:
            data_path: Caminho para o arquivo CSV de dados
        """
        self.data_path = Path(data_path)
        self.df: Optional[pd.DataFrame] = None
        self.metadata: Dict[str, Any] = {}
        
    def load_data(self) -> pd.DataFrame:
        """
        Carrega os dados do arquivo CSV
        
        Returns:
            DataFrame com os dados carregados
        """
        try:
            logger.info(f"Carregando dados de {self.data_path}")
            
            # Carregar dados com configurações otimizadas
            self.df = pd.read_csv(
                self.data_path,
                sep=';',
                encoding='utf-8-sig',
                low_memory=False
            )
            
            # Processar dados
            self._process_data()
            
            # Gerar metadata
            self._generate_metadata()
            
            logger.success(f"Dados carregados com sucesso: {len(self.df):,} registros")
            return self.df
            
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {e}")
            raise
    
    def _process_data(self):
        """Processa e limpa os dados"""
        if self.df is None:
            return
            
        logger.info("Processando dados...")
        
        # Converter datas
        self.df['date'] = pd.to_datetime(self.df['date'], format='%d/%m/%Y')
        
        # Adicionar colunas derivadas
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['quarter'] = self.df['date'].dt.quarter
        self.df['day_of_week'] = self.df['date'].dt.day_name()
        
        # Calcular métricas derivadas
        self.df['quantity_diff'] = self.df['actual_quantity'] - self.df['planned_quantity']
        self.df['price_diff'] = self.df['actual_price'] - self.df['planned_price']
        self.df['revenue'] = self.df['actual_quantity'] * self.df['actual_price']
        self.df['planned_revenue'] = self.df['planned_quantity'] * self.df['planned_price']
        self.df['revenue_diff'] = self.df['revenue'] - self.df['planned_revenue']
        
        # Calcular percentuais
        self.df['quantity_achievement'] = (
            self.df['actual_quantity'] / self.df['planned_quantity'].replace(0, np.nan)
        ) * 100
        
        # Tratar valores ausentes em promotion_type
        self.df['promotion_type'] = self.df['promotion_type'].fillna('None')
        
        # Adicionar flags
        self.df['has_promotion'] = self.df['promotion_type'] != 'None'
        self.df['over_planned'] = self.df['quantity_diff'] > 0
        self.df['under_planned'] = self.df['quantity_diff'] < 0
        
        logger.info("Processamento de dados concluído")
    
    def _generate_metadata(self):
        """Gera metadata sobre o dataset"""
        if self.df is None:
            return
            
        self.metadata = {
            'total_records': len(self.df),
            'total_columns': len(self.df.columns),
            'memory_usage_mb': self.df.memory_usage(deep=True).sum() / 1024**2,
            'date_range': {
                'start': self.df['date'].min(),
                'end': self.df['date'].max(),
                'days': (self.df['date'].max() - self.df['date'].min()).days
            },
            'unique_counts': {
                'products': self.df['product_id'].nunique(),
                'locations': self.df['local'].nunique(),
                'dates': self.df['date'].nunique()
            },
            'summary_stats': {
                'total_revenue': self.df['revenue'].sum(),
                'avg_quantity': self.df['actual_quantity'].mean(),
                'avg_price': self.df['actual_price'].mean(),
                'promotion_rate': self.df['has_promotion'].mean() * 100
            }
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Retorna resumo dos dados
        
        Returns:
            Dicionário com resumo dos dados
        """
        if self.df is None:
            raise ValueError("Dados não carregados. Execute load_data() primeiro.")
            
        return {
            'metadata': self.metadata,
            'columns': list(self.df.columns),
            'dtypes': self.df.dtypes.to_dict(),
            'sample_data': self.df.head().to_dict('records')
        }
    
    def get_data(self) -> pd.DataFrame:
        """
        Retorna o DataFrame carregado
        
        Returns:
            DataFrame com os dados
        """
        if self.df is None:
            raise ValueError("Dados não carregados. Execute load_data() primeiro.")
        return self.df.copy()
    
    def filter_data(self, **filters) -> pd.DataFrame:
        """
        Filtra os dados baseado nos parâmetros fornecidos
        
        Args:
            **filters: Filtros a serem aplicados
            
        Returns:
            DataFrame filtrado
        """
        if self.df is None:
            raise ValueError("Dados não carregados. Execute load_data() primeiro.")
            
        filtered_df = self.df.copy()
        
        for column, value in filters.items():
            if column in filtered_df.columns:
                if isinstance(value, list):
                    filtered_df = filtered_df[filtered_df[column].isin(value)]
                else:
                    filtered_df = filtered_df[filtered_df[column] == value]
        
        return filtered_df
    
    def get_top_products(self, n: int = 10, metric: str = 'revenue') -> pd.DataFrame:
        """
        Retorna os top N produtos por métrica especificada
        
        Args:
            n: Número de produtos a retornar
            metric: Métrica para ranking ('revenue', 'quantity', 'frequency')
            
        Returns:
            DataFrame com top produtos
        """
        if self.df is None:
            raise ValueError("Dados não carregados. Execute load_data() primeiro.")
            
        if metric == 'revenue':
            return (self.df.groupby('product_id')['revenue']
                   .sum()
                   .sort_values(ascending=False)
                   .head(n)
                   .reset_index())
        elif metric == 'quantity':
            return (self.df.groupby('product_id')['actual_quantity']
                   .sum()
                   .sort_values(ascending=False)
                   .head(n)
                   .reset_index())
        elif metric == 'frequency':
            return (self.df['product_id']
                   .value_counts()
                   .head(n)
                   .reset_index())
        else:
            raise ValueError("Métrica deve ser 'revenue', 'quantity' ou 'frequency'")


def load_sales_data(data_path: str) -> SalesDataLoader:
    """
    Função utilitária para carregar dados de vendas
    
    Args:
        data_path: Caminho para o arquivo de dados
        
    Returns:
        Instância do SalesDataLoader com dados carregados
    """
    loader = SalesDataLoader(data_path)
    loader.load_data()
    return loader

