from datetime import datetime, timezone

def calculate_age(timestamp):

    measurement_time = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )

    current_time = datetime.now(timezone.utc)

    age = current_time - measurement_time

    age_minutes = age.total_seconds() / 60

    return age_minutes

def classify_freshness(age_minutes):

    if age_minutes <= 60:
        return "Fresh"

    elif age_minutes <= 360:
        return "Moderately Fresh"

    elif age_minutes <= 1440:
        return "Stale"

    else:
        return "Very Stale"
    
def get_fresh_measurements(measurements, max_age_minutes=360):

    fresh_measurements = []

    for measurement in measurements:

        age = calculate_age(measurement["timestamp"])

        if 0 <= age <= max_age_minutes:
            fresh_measurements.append({
                **measurement,
                "age_minutes": age
            })

    return fresh_measurements