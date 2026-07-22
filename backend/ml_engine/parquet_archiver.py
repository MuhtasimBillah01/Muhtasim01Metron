import polars as pl
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class ParquetArchiver:
    """
    1000% Professional Parquet Archiver.
    Archives raw database data into highly compressed .parquet files for ML training.
    """
    def __init__(self, output_dir: str = "data_lake/"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def archive_dataframe(self, df: pl.DataFrame, filename_prefix: str):
        """Saves a Polars DataFrame to a Parquet file partitioned by date."""
        today = datetime.now().strftime("%Y-%m-%d")
        filepath = os.path.join(self.output_dir, f"{filename_prefix}_{today}.parquet")
        
        try:
            # ZSTD compression provides the best balance of extremely small file size and fast reading
            df.write_parquet(filepath, compression="zstd")
            logger.info(f"Archived {len(df)} rows to {filepath}")
        except Exception as e:
            logger.error(f"Failed to archive parquet: {e}")
