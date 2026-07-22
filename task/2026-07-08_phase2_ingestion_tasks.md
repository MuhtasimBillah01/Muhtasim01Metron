# Phase 2 Tasks: Real-time Data Ingestion & Streaming
**Date:** 2026-07-08

## 📝 To-Do List (1000% Modular & Advanced Future-Proof Architecture)

- `[x]` **1. Dynamic Hot-Config System (Hybrid)**
  - `[x]` Setup `.env` template with `OANDA_API_TOKEN` and `MT5_LOGIN` for the user to fill.
  - `[x]` Create `backend/core/hot_config.py` using **Redis Pub/Sub** for instant config updates across all nodes.
  - `[x]` Implement local `config.yml` as a fallback mechanism if Redis is unreachable.
  - `[x]` Integrate strictly typed validation for all incoming configuration variables to prevent runtime panics.

- `[x]` **2. Core Engine Resiliency, Base Classes & Proper Data Structures**
  - `[x]` Implement `backend/core/circuit_breaker.py` with **Exponential Backoff** and custom state-machine logic.
  - `[x]` Create `backend/ingestion/base_streamer.py` (Abstract Base Class) following SOLID principles.
  - `[x]` Setup Graceful Shutdown logic and **Dead Letter Queue (DLQ)** handler so absolutely no data/information is ever lost.
  - `[x]` Define robust base `Pydantic V2` schemas for generalized market tick data.

- `[x]` **3. Multi-Exchange Ingestion (Crypto & Forex)**
  - `[x]` Implement `backend/ingestion/crypto/binance_ws.py` using `websockets` and `asyncio` for zero latency.
  - `[x]` Implement `backend/ingestion/forex/oanda_stream.py` for Oanda API streaming with HTTP chunk handling.
  - `[x]` Implement `backend/ingestion/forex/mt5_bridge.py` for MT5 active streaming.
  - `[x]` Validate all streams internally using the strictly typed **Pydantic V2** schemas created in step 2.

- `[x]` **4. Processor Engine (Proper RAM Management & Data Structures)**
  - `[x]` Create `backend/processor/batch_manager.py` with **Time & Size Hybrid Batching** (dispatch if 500 records OR 100ms reached).
  - `[x]` Add **Polars** integration for memory-efficient real-time vectorized aggregation, explicitly keeping RAM footprint under 200MB.
  - `[x]` Implement active Python Garbage Collection (GC) profiling hooks to prevent memory leaks during prolonged high-frequency bursts.
  - `[x]` Update `backend/processor/stream_router.py` to route Signals to Redis and Bulk data to Kafka. Format Kafka payload in **Apache Avro/Protobuf**.

- `[x]` **5. Mandatory System, Database & Schema Verifications**
  - `[x]` **MANDATORY:** Verify all `Pydantic` validation schemas map exactly to SQLAlchemy/SQLModel table definitions.
  - `[x]` **MANDATORY:** Check and confirm that **Frontend** websocket API connectivity works seamlessly.
  - `[x]` **MANDATORY:** Verify **Backend** routing logic accurately delivers all data without loss.
  - `[x]` **MANDATORY:** Verify **Database** row/column parameters are updated correctly and handle high-volume inserts.
  - `[x]` **MANDATORY:** Generate, run, and review **Alembic** migrations to ensure 100% DB schema parity.
  - `[x]` Create `verification/2026-07-08_verify_phase2.py` using **Real Testnet APIs** (NO MOCK DATA) to execute end-to-end data flow testing.
