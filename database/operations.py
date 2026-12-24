#interact with the data
from connections import (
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
    return measurements.find_one({"sensor_id":sensor_id})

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
