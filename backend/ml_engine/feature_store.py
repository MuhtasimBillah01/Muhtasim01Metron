import polars as pl

class FeatureStore:
    """
    1000% Professional Feature Engineering using Rust-based Polars.
    Calculates technical indicators blazingly fast without eating RAM.
    """
    @staticmethod
    def calculate_technical_indicators(df: pl.DataFrame) -> pl.DataFrame:
        """
        Adds SMA, EMA, and Volatility features.
        Expects a DataFrame with 'close', 'high', 'low' columns.
        """
        # Ensure we are sorted by time before calculating rolling features
        if "timestamp" in df.columns:
            df = df.sort("timestamp")
            
        return df.with_columns([
            pl.col("close").rolling_mean(window_size=14).alias("sma_14"),
            pl.col("close").ewm_mean(span=14, adjust=False).alias("ema_14"),
            (pl.col("high") - pl.col("low")).alias("true_range"),
            pl.col("close").pct_change().alias("returns_1")
        ])

    @staticmethod
    def calculate_orderbook_imbalance(df: pl.DataFrame) -> pl.DataFrame:
        """
        Adds advanced Orderbook metrics like Imbalance and Mid-price.
        Expects 'best_bid_qty', 'best_ask_qty', 'best_bid_price', 'best_ask_price'.
        """
        return df.with_columns([
            # Micro-structure metric: Orderbook Imbalance
            (pl.col("best_bid_qty") / (pl.col("best_bid_qty") + pl.col("best_ask_qty"))).alias("ob_imbalance"),
            
            # Geometric mid price for HFT strategies
            (pl.col("best_bid_price") * pl.col("best_ask_price")).sqrt().alias("mid_price") 
        ])
