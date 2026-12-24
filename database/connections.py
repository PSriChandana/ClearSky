#Configuring the database,selecting collections and constraints setup
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

MONGO_URI = "mongodb://localhost:27017/"

try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    # Verify that MongoDB is reachable
    client.admin.command("ping")

    print("Connected to MongoDB successfully!")

    # Select database
    db = client["ClearSky"]

    # Select collections
    stations = db["Stations"]
    measurements = db["Measurements"]
    sensor_metadata = db["sensor_metadata"]

    stations.create_index("station_id", unique=True)

    measurements.create_index(
        [("sensor_id", 1), ("timestamp", 1)],
        unique=True
    )

    sensor_metadata.create_index("sensor_id", unique=True)
except ConnectionFailure as e:
    print("MongoDB connection failed:", e)
    raise
