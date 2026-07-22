import asyncio
import logging
from ingestors.buffer import layer_2_buffer
from ingestors.pipeline.layer3_parser import Layer3Parser
from ingestors.pipeline.layer4_validator import Layer4Validator
from ingestors.pipeline.layer5_normalizer import Layer5Normalizer
from ingestors.pipeline.layer6_orderbook import orderbook_engine
from ingestors.pipeline.layer7_enrichment import Layer7Enrichment
from ingestors.pipeline.layer8_redis_bus import redis_bus
from ingestors.pipeline.layer9_archival import archival_db

logger = logging.getLogger(__name__)

class PipelineManager:
    """
    Orchestrates data flow from Layer 2 through Layers 3, 4, and 5.
    Then passes clean, normalized data to Layer 6 (Orderbook) and Layer 8 (Redis Bus).
    """
    
    def __init__(self):
        self.is_running = False

    async def start(self):
        self.is_running = True
        logger.info("PipelineManager started: Listening to Layer 2 Buffer")
        
        while self.is_running:
            # 1. Pull batch from Layer 2 (Blocks until data is available)
            raw_batch = await layer_2_buffer.get_all()
            
            clean_events = []
            
            for raw_packet in raw_batch:
                # 2. Layer 3: Parse
                parsed_events = Layer3Parser.parse(raw_packet)
                
                for event in parsed_events:
                    # 3. Layer 4: Validate
                    if not Layer4Validator.validate(event):
                        continue # Drop invalid
                        
                    # 4. Layer 5: Normalize
                    normalized = Layer5Normalizer.normalize(event)
                    clean_events.append(normalized)
                    
            if clean_events:
                await self.route_clean_data(clean_events)
                
    async def route_clean_data(self, clean_events: list):
        """
        Routes the normalized 100% clean data through L6 (Orderbook), 
        L7 (Enrichment), and finally L8 (Redis Bus).
        """
        if not redis_bus.is_connected:
            await redis_bus.connect()

        for event in clean_events:
            # Layer 6: Orderbook Reconstruction
            l6_event = orderbook_engine.process(event)
            
            # Layer 7: Metric Enrichment
            l7_event = Layer7Enrichment.enrich(l6_event)
            
            # Layer 8: Publish to High-Speed Memory Bus
            await redis_bus.publish(l7_event)
            
            # Layer 9: Asynchronous Batch Archival
            await archival_db.save(l7_event)

    def stop(self):
        self.is_running = False
