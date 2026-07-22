from sqlalchemy.orm import Session
from models import BotConfig
from api_gateway.schemas.bot_schema import BotConfigCreate
import json

class BotRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_bot(self, bot_id: int):
        return self.db.query(BotConfig).filter(BotConfig.id == bot_id).first()

    def get_bots(self, skip: int = 0, limit: int = 100):
        return self.db.query(BotConfig).offset(skip).limit(limit).all()

    def create_bot(self, bot_config: BotConfigCreate):
        # Convert Pydantic sub-models to dicts so SQLAlchemy JSON column handles them
        db_bot = BotConfig(
            name=f"{bot_config.symbol} Bot",
            market_type=bot_config.marketType,
            exchange=bot_config.exchange,
            symbol=bot_config.symbol,
            trading_mode=bot_config.tradingMode,
            trading_environment=bot_config.tradingEnvironment,
            status="running", # By default start running when deployed, or could be 'stopped'
            strategy_config=bot_config.strategyConfig.model_dump(),
            risk_config=bot_config.riskConfig.model_dump(),
            indicator_config=bot_config.indicatorConfig.model_dump(),
            mtf_config=bot_config.mtfConfig.model_dump()
        )
        self.db.add(db_bot)
        self.db.commit()
        self.db.refresh(db_bot)
        return db_bot

    def update_bot_status(self, bot_id: int, status: str):
        bot = self.get_bot(bot_id)
        if bot:
            bot.status = status
            self.db.commit()
            self.db.refresh(bot)
        return bot
