import math

def calculate_distance(lat1, lon1, lat2, lon2):
    #Haversine formula to calculate distance between two points on the Earth
    # Convert degrees to radians
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    d = 6371 * c  # Radius of Earth in kilometers
    return d


print(calculate_distance(
    17.4559, 78.4332,
    17.4559, 78.4332
))