
import os
import requests
import pandas as pd

API_KEY = os.environ.get("OPENAQ_API_KEY")

LOCATION_ID = 5647

BASE_URL = "https://api.openaq.org/v3"

headers = {
    "X-API-Key": API_KEY
}


def get_station_details(location_id):

    url = f"{BASE_URL}/locations/{location_id}"

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    data = response.json()

    return data["results"][0]


def get_latest_measurements(location_id):

    url = f"{BASE_URL}/locations/{location_id}/latest"

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    return response.json()["results"]


def process_station(location_id):

    # 1. Fetch station details
    station = get_station_details(location_id)

    # 2. Create sensor ID -> pollutant mapping
    sensor_lookup = {}

    for sensor in station["sensors"]:
        sensor_lookup[sensor["id"]] = {
            "pollutant": sensor["parameter"]["name"],
            "unit": sensor["parameter"]["units"]
        }

    # 3. Fetch latest readings
    latest_data = get_latest_measurements(location_id)

    # 4. Extract required information
    cleaned_data = []

    for item in latest_data:

        sensor_id = item["sensorsId"]

        sensor_info = sensor_lookup.get(sensor_id)

        if not sensor_info:
            continue

        pollutant = sensor_info["pollutant"]

        if pollutant not in ["pm25", "pm10"]:
            continue

        cleaned_data.append({
            "pollutant": pollutant,
            "value": item["value"],
            "unit": sensor_info["unit"],
            "timestamp": item["datetime"]["utc"],
            "station_id": location_id
        })

    # 5. Return structured output
    return {
        "station_name": station["name"],
        "coordinates": station["coordinates"],
        "measurements": cleaned_data
    }
def process_data(data):

    station = data["station_name"]

    latitude = data["coordinates"]["latitude"]
    longitude = data["coordinates"]["longitude"]

    measurements = []

    for item in data["measurements"]:

        measurement = {
            "pollutant": item["pollutant"],
            "value": item["value"],
            "unit": item["unit"],
            "timestamp": item["timestamp"]
        }

        measurements.append(measurement)

    return {
        "station": station,
        "latitude": latitude,
        "longitude": longitude,
        "measurements": measurements
    }

def get_nearby_stations(latitude, longitude, radius=10000):

    url = "https://api.openaq.org/v3/locations"

    params = {
        "coordinates": f"{latitude},{longitude}",
        "radius": radius,
        "limit": 100
    }

    response = requests.get(
        url,
        headers=headers,
        params=params
    )

    response.raise_for_status()

    return response.json()


def get_all_measures(lat,lon):
    nearby_data = get_nearby_stations(
    lat,lon
    )

    all_measurements = []

    for station in nearby_data["results"]:

        station_id = station["id"]

        try:
            result = process_station(station_id)

            processed = process_data(result)

            all_measurements.append(processed)

            print("Processed:", processed["station"])

        except requests.exceptions.RequestException as e:
            print(f"Failed for {station['name']}: {e}")
    return all_measurements
    #for station in all_measurements:

       # print("\nStation:", station["station"])
       # print("Coordinates:",

    #      station["latitude"],
    #         station["longitude"])

    #    for measurement in station["measurements"]:

    #       print(
    #           measurement["pollutant"],
    #            measurement["value"],
    #           measurement["unit"],
    #           measurement["timestamp"]
    #       )

def create_dataframe(all_measurements):

    rows = []

    for station in all_measurements:

        for measurement in station["measurements"]:

            rows.append({
                "station": station["station"],
                "latitude": station["latitude"],
                "longitude": station["longitude"],
                "pollutant": measurement["pollutant"],
                "value": measurement["value"],
                "unit": measurement["unit"],
                "timestamp": measurement["timestamp"]
            })

    df = pd.DataFrame(rows)

    return df

print(create_dataframe(get_all_measures(
    17.4559458,
    78.4332152
)).info())
if not API_KEY:
    raise ValueError("OPENAQ_API_KEY environment variable is missing")

result = process_station(LOCATION_ID)
processed_data = process_data(result)

#print(processed_data)

#print(result)
