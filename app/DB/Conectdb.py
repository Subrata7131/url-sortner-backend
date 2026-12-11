from os import getenv

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(getenv("MONGO_URI"))

url_db = client["app"] ["Urls"]

def connect_db():
    try:
        client.admin.command("ping")
        print("MongoDB Connected")
    except Exception as e:
        print("Connection Failed:", e)