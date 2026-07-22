import logging
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict

# Assuming we have security layer ready
# from api.layer13_security import verify_api_key

logger = logging.getLogger(__name__)

class Layer12Gateway:
    """
    Layer 12: API Routing & WebSockets.
    Serves as the bridge between the high-speed backend bus (Redis) and the Frontend.
    """
    def __init__(self):
        self.app = FastAPI(title="Antigravity 17-Layer Trading Engine API")
        
        # CORS to allow frontend
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"], # In production, restrict this
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        self.active_connections: List[WebSocket] = []
        self._setup_routes()

    def _setup_routes(self):
        @self.app.get("/")
        async def root():
            return {"status": "Layer 12 API Gateway is Online", "system": "Green"}

        # HTTP Route for downloading Data Vault Historical Zips
        @self.app.get("/api/v1/vault/download")
        async def download_historical_data(symbol: str, start_ts: int, end_ts: int):
            # In Phase 4.6 context, this will hook into Layer 10 & 11
            # For now, it's a stub waiting for the frontend integration
            return {"message": "Data Vault Query Initiated", "symbol": symbol}

        # WebSocket Route for Live Market Data
        @self.app.websocket("/ws/market")
        async def market_data_stream(websocket: WebSocket):
            # In a real setup, we would inject Layer 13 Auth here
            # await verify_api_key(websocket)
            
            await websocket.accept()
            self.active_connections.append(websocket)
            logger.info(f"New frontend client connected. Total: {len(self.active_connections)}")
            
            try:
                # The pipeline manager / Layer 8 Redis Bus will push to this websocket
                # Here we just keep the connection alive to receive client commands
                while True:
                    data = await websocket.receive_text()
                    # Parse client commands (e.g., subscribe to 'BTC/USDT')
                    logger.debug(f"Client message: {data}")
            except WebSocketDisconnect:
                self.active_connections.remove(websocket)
                logger.info("Frontend client disconnected.")

    async def broadcast_market_data(self, message: dict):
        """
        Called by Layer 8 (Redis Bus) listener to push live data to all connected React clients.
        """
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except RuntimeError:
                pass # Connection already closed

# Global API App
gateway = Layer12Gateway()
app = gateway.app
