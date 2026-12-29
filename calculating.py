from logic import distance
from main import *

lat1=17.4559458
lon1=78.4332152

all=get_all_measures(lat1,lon1)
req_distance=[]
i=0
for station in all:
    req_distance.append(distance.calculate_distance(lat1,lon1,station['latitude'],station['longitude']))
    print(f"Distance from ({lat1},{lon1}) to ({station['latitude']},{station['longitude']}): {req_distance[i]} km")
    i+=1
req_distance.sort()
print("Sorted distances:")
for d in req_distance:
    print(f" {d} km")