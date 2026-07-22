import logging
import clickhouse_connect

logger = logging.getLogger(__name__)

class ClickHouseManager:
    """
    Ultra-Fast OLAP ClickHouse Connection Manager.
    Optimized for massive batch inserts of Ticks and Orderbook data.
    """
    def __init__(self, host: str = 'clickhouse', port: int = 8123, username: str = 'default', password: str = 'password'):
        try:
            self.client = clickhouse_connect.get_client(
                host=host, 
                port=port, 
                username=username, 
                password=password,
                compress=True # Use LZ4 compression over HTTP to save RAM/Bandwidth
            )
            logger.info("Connected to ClickHouse successfully.")
            self._initialize_schemas()
        except Exception as e:
            logger.error(f"ClickHouse Connection Error: {e}")

    def _initialize_schemas(self):
        """Creates MergeTree tables if they don't exist. Proper HFT Data Structures."""
        # L2 Orderbook Schema
        self.client.command("""
        CREATE TABLE IF NOT EXISTS orderbook_data (
            timestamp DateTime64(3) CODEC(DoubleDelta, LZ4),
            symbol LowCardinality(String),
            best_bid_price Float64,
            best_bid_qty Float64,
            best_ask_price Float64,
            best_ask_qty Float64,
            orderbook_imbalance Float32
        ) ENGINE = MergeTree()
        ORDER BY (symbol, timestamp)
        """)

        # Tick / Trade Data Schema
        self.client.command("""
        CREATE TABLE IF NOT EXISTS trade_ticks (
            timestamp DateTime64(3),
            symbol LowCardinality(String),
            price Float64,
            qty Float64,
            is_buyer_maker UInt8,
            liquidation_flag UInt8
        ) ENGINE = MergeTree()
        ORDER BY (symbol, timestamp)
        """)
        logger.info("ClickHouse schemas initialized perfectly.")

    def insert_batch(self, table_name: str, data: list, column_names: list):
        """Batch insert raw data. Capable of millions of rows per second."""
        try:
            self.client.insert(table_name, data, column_names=column_names)
        except Exception as e:
            logger.error(f"ClickHouse Insert Error into {table_name}: {e}")

    def close(self):
        """Graceful shutdown"""
        self.client.close()
        logger.info("ClickHouse connection closed gracefully.")
