from sqlalchemy.orm import Session
from api_gateway.repositories.bot_repository import BotRepository
from api_gateway.schemas.bot_schema import BotConfigCreate
from fastapi import HTTPException

class BotService:
    def __init__(self, db: Session):
        self.repo = BotRepository(db)

    def deploy_bot(self, bot_data: BotConfigCreate):
        """
        Business logic for deploying a bot.
        Validates risk parameters, checks exchange connectivity, etc.
        """
        # Example validation: if risk is too high, reject
        if bot_data.riskConfig.riskPerTrade > 5.0:
            raise HTTPException(status_code=400, detail="Risk per trade exceeds maximum allowed (5%)")
        
        # Save to database
        bot = self.repo.create_bot(bot_data)
        
        # Here we would also dispatch a message to the trading engine / celery worker
        # to actually start the bot process.
        
        return bot

    def get_all_bots(self):
        return self.repo.get_bots()

    def get_bot(self, bot_id: int):
        bot = self.repo.get_bot(bot_id)
        if not bot:
            raise HTTPException(status_code=404, detail="Bot not found")
        return bot

    def stop_bot(self, bot_id: int):
        bot = self.repo.update_bot_status(bot_id, "stopped")
        if not bot:
            raise HTTPException(status_code=404, detail="Bot not found")
        # Here we would dispatch a message to stop the actual trading process
        return bot
