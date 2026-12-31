from datetime import datetime, timezone

def calculate_age(timestamp):

    measurement_time = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )

    current_time = datetime.now(timezone.utc)

    age = current_time - measurement_time

    age_minutes = age.total_seconds() / 60

    return age_minutes