from logic import distance
from main import *
from logic.freshness import calculate_age,classify_freshness,get_fresh_measurements


lat1=17.4559458
lon1=78.4332152

all=get_all_measures(lat1,lon1)
req_distance=[]
i=0
for station in all:
    req_distance.append({"station": station, "distance": distance.calculate_distance(lat1,lon1,station['latitude'],station['longitude'])})
    print(f"Distance from ({lat1},{lon1}) to ({station['latitude']},{station['longitude']}): {req_distance[i]['distance']} km")
    i+=1
req_distance.sort(key=lambda x: x['distance'])
print("Sorted distances:")
for d in req_distance:
    print(f"{d['station']['station']}: {d['distance'] } km")

def filter_nearby_stations(stations, radius_km):

    nearby_stations = []

    for item in stations:

        if item["distance"] <= radius_km:
            nearby_stations.append(item)

    return nearby_stations
for station in all:

    print(f"\n{station['station']}")

    for measurement in station["measurements"]:

        age = calculate_age(measurement["timestamp"])
        status=classify_freshness(age)
        print(
            f"{measurement['pollutant']} : "
            f"{age:.2f} minutes old"
            f" - Status: {status}"
        )

for item in filter_nearby_stations(req_distance, 10):

    station = item["station"]

    fresh = get_fresh_measurements(
        station["measurements"]
    )

    print(f"\n{station['station']}")
    print(f"Distance: {item['distance']:.2f} km")
    print(f"Fresh measurements: {len(fresh)}")

    for measurement in fresh:
        print(
            measurement["pollutant"],
            measurement["value"],
            measurement["age_minutes"]
        )