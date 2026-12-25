from operations import (
    insert_station,
    get_station,
    update_station,
    delete_station, 
    upsert_station 
    
    )

data={
    "station_id": 93,
    "station_name": "Funky Station",
    "latitude": 1.45,
    "longitude": 8.43
}


res=upsert_station(data)
print(get_station(999))


