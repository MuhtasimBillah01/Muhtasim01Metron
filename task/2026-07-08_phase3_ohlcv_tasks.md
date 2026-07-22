# Phase 3 (Layer 6): Apex HFT Aggregation Tasks

## Phase 3.1: Immutable Schema & Hypertable Parity (Zero Data Loss)
- `[x]` **1. Schema Creation**
  - `[x]` Create `backend/schemas/ohlcv.py`. Implement `OHLCVCandle` with strict `Decimal` types and `ticks_count`.
- `[x]` **2. SQLModel & TimescaleDB**
  - `[x]` Update `backend/database/models.py` -> `OHLCVDataDB`.
  - `[x]` Configure Alembic to execute TimescaleDB hypertable partitioning `SELECT create_hypertable('ohlcv_data', 'timestamp')`.
  - `[x]` Run DB Migration and Verify.

---

## Phase 3.2: NumPy Ring Buffer Optimization (Proper RAM Management)
- `[x]` **1. Aggregator Refactoring**
  - `[x]` Open `ta_smc_engine/aggregator.py`.
  - `[x]` Replace `collections.deque` and Python Dictionaries with a Pre-allocated 2D NumPy Array (`np.zeros`) per symbol/timeframe.
  - `[x]` Implement circular pointer logic for updating candles to completely eliminate Garbage Collection (GC) pauses.
  - `[x]` Verify Ring Buffer logic using a standalone test.

---

## Phase 3.3: Resilient Stream Listener (1000% Modular Routing)
- `[x]` **1. Feed Listener Microservice**
  - `[x]` Create `backend/engines/ta_smc_engine/feed_listener.py`.
  - `[x]` Dynamically fetch active timeframes from `HotConfig`.
  - `[x]` Implement **Redis Streams Consumer Group (`XREADGROUP`)** instead of Pub/Sub to guarantee zero dropped ticks if the worker restarts.

---

## Phase 3.4: Backpressured Database Archiver
- `[x]` **1. Bulk Insertion Logic**
  - `[x]` Buffer closed candles into an async batch queue in `feed_listener.py`.
  - `[x]` Bulk insert (`executemany`) into TimescaleDB every 3 seconds.
  - `[x]` Send `XACK` to Redis Stream ONLY after a successful DB commit (At-Least-Once Delivery Guarantee).
  - `[x]` Broadcast payload to `ohlcv_data:*` channel.

---

## Phase 3.5: 17-Layer Chaos Verification
- `[x]` **1. Full End-to-End Test**
  - `[x]` Execute `verification/2026-07-08_verify_phase3_chaos.py`.
  - `[x]` Forcefully terminate the aggregator process for 5 seconds while ticks flow, restart it, and verify exact mathematical parity of candles (Proof of Zero Data Loss).
