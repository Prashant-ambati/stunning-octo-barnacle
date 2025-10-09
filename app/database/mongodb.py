from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
from typing import List, Dict, Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class MongoDB:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database = None
        self.summaries_collection = None
        
    async def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = AsyncIOMotorClient(settings.MONGODB_URL)
            
            # Test connection
            await self.client.admin.command('ping')
            
            self.database = self.client[settings.DATABASE_NAME]
            self.summaries_collection = self.database.summaries
            
            # Create indexes
            await self._create_indexes()
            
            logger.info("✅ Connected to MongoDB successfully!")
            
        except ConnectionFailure as e:
            logger.error(f"❌ Failed to connect to MongoDB: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"❌ MongoDB connection error: {str(e)}")
            raise
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            logger.info("✅ Disconnected from MongoDB")
    
    async def _create_indexes(self):
        """Create database indexes for better performance"""
        try:
            # Index on timestamp for sorting
            await self.summaries_collection.create_index("timestamp")
            
            # Index on text hash for duplicate detection
            await self.summaries_collection.create_index("text_hash")
            
            # Compound index for analytics
            await self.summaries_collection.create_index([
                ("timestamp", -1),
                ("input_length", 1),
                ("summary_length", 1)
            ])
            
            logger.info("✅ Database indexes created")
            
        except Exception as e:
            logger.warning(f"⚠️ Failed to create indexes: {str(e)}")
    
    async def save_summary(
        self,
        text: str,
        summary: str,
        metadata: Dict
    ) -> str:
        """Save a summary to the database"""
        try:
            import hashlib
            
            # Create text hash for duplicate detection
            text_hash = hashlib.md5(text.encode()).hexdigest()
            
            document = {
                "text": text,
                "summary": summary,
                "text_hash": text_hash,
                "timestamp": datetime.utcnow(),
                "metadata": metadata
            }
            
            result = await self.summaries_collection.insert_one(document)
            
            logger.info(f"✅ Summary saved with ID: {result.inserted_id}")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"❌ Failed to save summary: {str(e)}")
            raise
    
    async def get_summary(self, summary_id: str) -> Optional[Dict]:
        """Get a summary by ID"""
        try:
            from bson import ObjectId
            
            result = await self.summaries_collection.find_one(
                {"_id": ObjectId(summary_id)}
            )
            
            if result:
                result["_id"] = str(result["_id"])
                
            return result
            
        except Exception as e:
            logger.error(f"❌ Failed to get summary: {str(e)}")
            return None
    
    async def get_history(
        self,
        limit: int = 10,
        skip: int = 0
    ) -> List[Dict]:
        """Get summarization history"""
        try:
            cursor = self.summaries_collection.find(
                {},
                {
                    "text": {"$substr": ["$text", 0, 200]},  # First 200 chars
                    "summary": 1,
                    "timestamp": 1,
                    "metadata.inference_time": 1,
                    "metadata.compression_ratio": 1
                }
            ).sort("timestamp", -1).skip(skip).limit(limit)
            
            results = []
            async for doc in cursor:
                doc["_id"] = str(doc["_id"])
                results.append(doc)
                
            return results
            
        except Exception as e:
            logger.error(f"❌ Failed to get history: {str(e)}")
            return []
    
    async def get_stats(self) -> Dict:
        """Get summarization statistics"""
        try:
            # Total summaries
            total_summaries = await self.summaries_collection.count_documents({})
            
            # Average metrics
            pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "avg_inference_time": {"$avg": "$metadata.inference_time"},
                        "avg_compression_ratio": {"$avg": "$metadata.compression_ratio"},
                        "avg_input_length": {"$avg": "$metadata.input_length"},
                        "avg_summary_length": {"$avg": "$metadata.summary_length"}
                    }
                }
            ]
            
            cursor = self.summaries_collection.aggregate(pipeline)
            avg_stats = await cursor.to_list(length=1)
            
            # Recent activity (last 24 hours)
            from datetime import timedelta
            yesterday = datetime.utcnow() - timedelta(days=1)
            recent_count = await self.summaries_collection.count_documents({
                "timestamp": {"$gte": yesterday}
            })
            
            stats = {
                "total_summaries": total_summaries,
                "recent_summaries_24h": recent_count,
                "averages": avg_stats[0] if avg_stats else {
                    "avg_inference_time": 0,
                    "avg_compression_ratio": 0,
                    "avg_input_length": 0,
                    "avg_summary_length": 0
                }
            }
            
            # Remove None _id
            if stats["averages"].get("_id") is None:
                del stats["averages"]["_id"]
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Failed to get stats: {str(e)}")
            return {
                "total_summaries": 0,
                "recent_summaries_24h": 0,
                "averages": {
                    "avg_inference_time": 0,
                    "avg_compression_ratio": 0,
                    "avg_input_length": 0,
                    "avg_summary_length": 0
                }
            }
    
    async def find_similar_summaries(
        self,
        text_hash: str,
        limit: int = 5
    ) -> List[Dict]:
        """Find similar summaries by text hash"""
        try:
            cursor = self.summaries_collection.find(
                {"text_hash": text_hash},
                {"summary": 1, "timestamp": 1, "metadata": 1}
            ).sort("timestamp", -1).limit(limit)
            
            results = []
            async for doc in cursor:
                doc["_id"] = str(doc["_id"])
                results.append(doc)
                
            return results
            
        except Exception as e:
            logger.error(f"❌ Failed to find similar summaries: {str(e)}")
            return []