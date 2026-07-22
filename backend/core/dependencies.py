from core.container import AppContainer
from core.interfaces import IMessageBroker
from infra.hybrid_broker.kafka_client import KafkaProducerManager
from processor.stream_router import StreamRouter
from processor.batch_manager import BatchManager
from core.hot_config import config_manager
import logging

logger = logging.getLogger(__name__)

def register_dependencies():
    """Register all dependencies in the IoC Container."""
    # 0. Register Serializer (Try MsgPack, fallback to JSON)
    from core.serialization import ISerializer, MsgPackSerializer, JsonSerializer
    try:
        import msgpack  # type: ignore
        AppContainer.register_factory(ISerializer, lambda: MsgPackSerializer())
        logger.info("Using High-Performance MsgPackSerializer.")
    except ImportError:
        AppContainer.register_factory(ISerializer, lambda: JsonSerializer())
        logger.warning("msgpack not found. Falling back to JsonSerializer. Install msgpack for HFT speeds.")

    # 1. Register Message Broker (ZMQ IPC Producer for true GIL Bypassing)
    from infra.ipc.zmq_producer import ZmqIpcProducer
    AppContainer.register_factory(IMessageBroker, lambda: ZmqIpcProducer(ipc_url="tcp://127.0.0.1:5555"))
    
    # 2. Register StreamRouter (injects IMessageBroker explicitly)
    AppContainer.register_factory(StreamRouter, lambda: StreamRouter(message_broker=AppContainer.resolve(IMessageBroker)))
    
    # 3. Register BatchManager (injects StreamRouter explicitly)
    AppContainer.register_factory(BatchManager, lambda: BatchManager(router=AppContainer.resolve(StreamRouter)))
    
    # 4. Register Consumer Side dependencies
    from infra.hybrid_broker.kafka_client import KafkaConsumerManager
    from processor_engine.stream_router import StreamRouter as ProcessorStreamRouter
    from processor_engine.clickhouse_writer import ClickHouseWriter
    from processor_engine.timescale_writer import TimescaleWriter
    
    # Clickhouse & Timescale Writers
    from infra.databases.clickhouse_client import ClickHouseManager
    from infra.databases.timescale_client import TimescaleDBManager
    
    AppContainer.register_factory(ClickHouseManager, lambda: ClickHouseManager())
    AppContainer.register_factory(TimescaleDBManager, lambda: TimescaleDBManager(db_url=config_manager.env.timescaledb_url))
    
    AppContainer.register_factory(ClickHouseWriter, lambda: ClickHouseWriter(db_manager=AppContainer.resolve(ClickHouseManager)))
    AppContainer.register_factory(TimescaleWriter, lambda: TimescaleWriter(db_manager=AppContainer.resolve(TimescaleDBManager)))
    
    # Kafka Consumer Manager
    brokers = config_manager.env.kafka_brokers
    AppContainer.register_factory(KafkaConsumerManager, lambda: KafkaConsumerManager(
        bootstrap_servers=brokers,
        group_id="hft_consumer_group_1",
        topics=["raw_ohlcv_topic", "raw_ticks_topic", "raw_orderbook_topic", "raw_metrics_topic"],
        serializer=AppContainer.resolve(ISerializer)
    ))
    
    # Processor Engine Router
    AppContainer.register_factory(ProcessorStreamRouter, lambda: ProcessorStreamRouter(
        kafka_consumer=AppContainer.resolve(KafkaConsumerManager),
        ch_writer=AppContainer.resolve(ClickHouseWriter),
        ts_writer=AppContainer.resolve(TimescaleWriter)
    ))
    
    logger.info("All dependencies registered in AppContainer.")
