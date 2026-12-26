
import os
import requests
import pandas as pd
from database.operations import save_station
API_KEY = os.environ.get("OPENAQ_API_KEY")
if not API_KEY:
    raise ValueError("OPENAQ_API_KEY environment variable is missing")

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
def get_historical_measurements(sensor_id, date_from, date_to):

    url = f"{BASE_URL}/sensors/{sensor_id}/hours"

    params = {
        "datetime_from": date_from,
        "datetime_to": date_to,
        "limit": 1000,
        "page": 1
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    print("Status code:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("API metadata:", data["meta"])
    print("Number of results:", len(data["results"]))

    return data["results"]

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


        cleaned_data.append({
            "sensor_id": sensor_id,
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
def process_data(data,location_id):

    station = data["station_name"]

    latitude = data["coordinates"]["latitude"]
    longitude = data["coordinates"]["longitude"]

    measurements = []

    for item in data["measurements"]:

        measurement = {
            "sensor_id": item["sensor_id"],
            "station_id": location_id,
            "pollutant": item["pollutant"],
            "value": item["value"],
            "unit": item["unit"],
            "timestamp": item["timestamp"]
        }

        measurements.append(measurement)

    return {
        "station_id": location_id,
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
        params=params,
        timeout=20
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

            processed = process_data(result,station_id)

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
                "sensor_id": measurement["sensor_id"],
                "station_id": station["station_id"],
                "station": station["station"],
                "latitude": station["latitude"],
                "longitude": station["longitude"],
                "pollutant": measurement["pollutant"],
                "value": measurement["value"],
                "unit": measurement["unit"],
                "timestamp": measurement["timestamp"]
            })

    return pd.DataFrame(rows)

def get_sensor_details(sensor_id):
    url = f"{BASE_URL}/sensors/{sensor_id}"

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()
    return response.json()["results"][0]



all_measurements = get_all_measures(
    17.4559458,
    78.4332152
)
# Save just the first station for testing
for station_data in all_measurements:
    save_station(station_data)
data_f = create_dataframe(all_measurements)

if data_f.empty:
    raise ValueError("No measurements were collected")


data_f["value"] = pd.to_numeric(data_f["value"], errors="raise")

data_f["timestamp"] = pd.to_datetime(
    data_f["timestamp"],
    utc=True,
    errors="raise"
)

# Find all unique PM2.5 sensor IDs
pm25_sensors = data_f[
    
    data_f["pollutant"] == "pm25"
]["sensor_id"].unique()

sensor_history = []

for sensor_id in pm25_sensors:

    try:
        details = get_sensor_details(int(sensor_id))

        sensor_history.append({
            "sensor_id": sensor_id,
            "pollutant": details["parameter"]["name"],
            "first_measurement": details["datetimeFirst"]["utc"],
            "last_measurement": details["datetimeLast"]["utc"]
        })

    except requests.exceptions.RequestException as e:
        print(f"Failed for sensor {sensor_id}: {e}")

sensor_history_df = pd.DataFrame(sensor_history)

print("\nPM2.5 sensor history:")
print(sensor_history_df.to_string(index=False))


# Select PM2.5 sensors with recent observations
active_sensor_ids = [12242129, 12237116]

historical_data = []

for sensor_id in active_sensor_ids:

    print(f"\nFetching history for sensor: {sensor_id}")

    historical = get_historical_measurements(
        sensor_id,
        "2026-12-13T00:00:00Z",
        "2026-12-21T00:00:00Z"
    )
    print("Readings received:", len(historical))

    for reading in historical:

        historical_data.append({
            "sensor_id": sensor_id,
            "value": reading["value"],
            "timestamp": reading["period"]["datetimeTo"]["utc"]
        })

historical_df = pd.DataFrame(historical_data)

print("\nHistorical Data:")
print(historical_df.head())

print("\nTotal historical readings:", len(historical_df))


print("Duplicate rows:", data_f.duplicated().sum())


weather_parameters = [
    "temperature",
    "relativehumidity",
    "wind_speed",
    "wind_direction"
]

weather_df = data_f[
    data_f["pollutant"].isin(weather_parameters)
].copy()

pollution_df = data_f[
    ~data_f["pollutant"].isin(weather_parameters)
].copy()

# 5. Check negative pollution readings
print("\nNegative pollution readings:")
print(pollution_df[pollution_df["value"] < 0])

# 6. Check pollutant units
print("\nUnits:")
print(data_f.groupby("pollutant")["unit"].unique())

# 7. Check station coverage
print("\nStation coverage:")
print(data_f.groupby("pollutant")["station"].nunique())

# 8. Generate pollution summary
summary = pollution_df.groupby(
    ["pollutant", "unit"]
)["value"].agg(
    readings="count",
    mean="mean",
    median="median",
    minimum="min",
    maximum="max",
    std_dev="std"
).round(2)

print("\nPollution Summary:")
print(summary)

# 9. Generate weather summary
print("\nWeather data:")
print(weather_df.head())

# 10. Prepare records for storage
records = data_f.copy()

records["timestamp"] = records["timestamp"].dt.strftime(
    "%Y-%m-%dT%H:%M:%SZ"
)

records = records.to_dict(orient="records")

test_sensor_id = data_f.iloc[0]["sensor_id"]

# ==========================================
# DATA QUALITY VALIDATION
# ==========================================

print("\n========== DATA QUALITY REPORT ==========")

# 1. Missing values
print("\nMissing values:")
print(data_f.isnull().sum())

# 2. Duplicate measurements
print("\nDuplicate sensor-timestamp combinations:")
print(
    data_f.duplicated(
        subset=["sensor_id", "timestamp"]
    ).sum()
)

# 3. Check invalid numerical values
print("\nNon-finite values:")
print(
    (~data_f["value"].map(
        lambda x: pd.notna(x) and float("-inf") < x < float("inf")
    )).sum()
)

# 4. Check timestamp range
print("\nTimestamp range:")
print("Oldest:", data_f["timestamp"].min())
print("Newest:", data_f["timestamp"].max())

# 5. Check unique units
print("\nPollutant-unit combinations:")
print(
    data_f.groupby(
        ["pollutant", "unit"]
    ).size()
)

# 6. Check historical duplicates
print("\nHistorical duplicate readings:")
if not historical_df.empty:
    print(
        historical_df.duplicated(
            subset=["sensor_id", "timestamp"]
        ).sum()
    )



