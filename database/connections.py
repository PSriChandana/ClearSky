from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["clearsky"]

stations = db["stations"]
measurements = db["measurements"]
sensor_metadata = db["sensor_metadata"]