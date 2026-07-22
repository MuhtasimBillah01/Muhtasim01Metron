from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from db_session import get_db
from api_gateway.schemas.bot_schema import BotConfigCreate, BotConfigResponse
from engines.services.bot_service import BotService
from engines.ta_smc_engine.mtf_engine.ai_suggester import AISuggester
from database.models import OHLCVDataDB
import numpy as np

router = APIRouter(
    prefix="/api/bots",
    tags=["Bots"]
)

@router.get("/ai-suggestion/{symbol}")
def get_ai_suggestion(symbol: str, db: Session = Depends(get_db)):
    # 1. Fetch the last 60 minutes of 1m OHLCV data for the given symbol
    candles = db.query(OHLCVDataDB).filter(
        OHLCVDataDB.symbol == symbol,
        OHLCVDataDB.timeframe == "1m"
    ).order_by(OHLCVDataDB.timestamp.desc()).limit(60).all()
    
    # 2. Format as Numpy array [T, O, H, L, C, V, Ticks]
    data = []
    # Reverse to make it chronological
    for c in reversed(candles):
        data.append([
            c.timestamp.timestamp(),
            float(c.open),
            float(c.high),
            float(c.low),
            float(c.close),
            float(c.volume),
            float(c.ticks_count)
        ])
    
    ohlcv_1m = np.array(data, dtype=np.float64) if data else np.array([])
    
    # 3. Call the real AI Suggester logic
    suggester = AISuggester()
    result = suggester.suggest_best_interval(ohlcv_1m)
    
    return result


@router.post("/config", response_model=BotConfigResponse)
def deploy_bot(bot_data: BotConfigCreate, db: Session = Depends(get_db)):
    service = BotService(db)
    return service.deploy_bot(bot_data)

@router.get("/config", response_model=List[BotConfigResponse])
def get_all_bots(db: Session = Depends(get_db)):
    service = BotService(db)
    return service.get_all_bots()

@router.get("/config/{bot_id}", response_model=BotConfigResponse)
def get_bot(bot_id: int, db: Session = Depends(get_db)):
    service = BotService(db)
    return service.get_bot(bot_id)

@router.post("/{bot_id}/stop", response_model=BotConfigResponse)
def stop_bot(bot_id: int, db: Session = Depends(get_db)):
    service = BotService(db)
    return service.stop_bot(bot_id)
