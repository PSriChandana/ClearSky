from operations import (
    insert_station,
    get_station,
    update_station,
    delete_station  
    
    )

data={
    "station_id": 999,
    "station_name": "Fun Station",
    "latitude": 15.45,
    "longitude": 78.43
}


res=update_station(999,data)
print(get_station(999))


