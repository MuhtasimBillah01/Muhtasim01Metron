import polars as pl
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    """
    1000% Professional ML Data Loader.
    Loads data for ML Training directly into Polars from Parquet Data Lake.
    """
    def __init__(self, data_lake_dir: str = "data_lake/"):
        self.data_lake_dir = data_lake_dir

    def load_training_data(self, pattern: str) -> pl.LazyFrame:
        """
        Loads multiple Parquet files lazily to save RAM.
        Example pattern: 'ohlcv_*.parquet'
        
        Using LazyFrame ensures that even if you have 100GB of Parquet files,
        it won't crash your RAM until you explicitly call .collect().
        """
        try:
            filepath = f"{self.data_lake_dir}/{pattern}"
            lazy_df = pl.scan_parquet(filepath)
            logger.info(f"Successfully created LazyFrame for {filepath}")
            return lazy_df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
