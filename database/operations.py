#interact with the data
from database.connections import (
    stations,
    measurements,
    sensor_metadata
)

#Insertion(Creation)

def insert_station(data):
    return stations.insert_one(data)

def insert_measurement(data):
    return measurements.insert_one(data)

def insert_sensor_metadata(data):
    return sensor_metadata.insert_one(data)

#MongoDB provides the IDs, so no need to provide those as arguments

#Read

def get_station(station_id):
    return stations.find_one({"station_id":station_id})

def get_measurements(sensor_id):
    return measurements.find({"sensor_id":sensor_id})

def get_sensor_metadata(sensor_id):
    return sensor_metadata.find_one({"sensor_id":sensor_id})

#Update

def update_station(station_id, updated_data):
    return stations.update_one(
        {"station_id":station_id},
        {"$set":updated_data})

#Here $set, updates the specified fields without replacing the entire document.
#Delete
def delete_station(station_id):
    return stations.delete_one({"station_id":station_id})

def upsert_station(data):
    return stations.update_one(
        {"station_id":data['station_id']},
        {"$set":data},
        upsert=True
    )

def upsert_measurement(data):
    return measurements.update_one(
        {
            "sensor_id": data["sensor_id"],
            "timestamp": data["timestamp"]
        },
        {"$set": data},
        upsert=True
    )


def upsert_sensor_metadata(data):
    return sensor_metadata.update_one(
        {"sensor_id": data["sensor_id"]},
        {"$set": data},
        upsert=True
    )

def save_station(station_data):
        station={
            "station_id":station_data["station_id"],
            "station_name":station_data["station"],
            "latitude":station_data["latitude"],
            "longitude":station_data["longitude"]
        }
        station_result=upsert_station(station)
        measurement_data=[]
        for measurement in station_data["measurements"]:
            result=upsert_measurement(measurement)
            measurement_data.append(result)
        return {
            "station":station_result,
            "measurements":measurement_data
        }