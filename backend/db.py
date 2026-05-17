"""MongoDB connection module."""
import os
from motor.motor_asyncio import AsyncIOMotorClient

_mongo_url = os.environ['MONGO_URL']
_db_name = os.environ['DB_NAME']

client = AsyncIOMotorClient(_mongo_url)
db = client[_db_name]

users_col = db.users
datasets_col = db.datasets
chat_col = db.chat_messages
reports_col = db.reports
