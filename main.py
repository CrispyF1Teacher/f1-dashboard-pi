import time
from datetime import datetime
from data.api_client import get_sessions, get_drivers, get_car_data

REPLAY_POINTS = 100
DELAY_SECONDS = 0.5
START_OFFSET_SECONDS = 15 * 60  # 15 minutes into the session


def choose_session(sessions):
    if not sessions:
        print("No sessions found.")
        return None

    print("\nAvailable sessions:")
    for i, session in enumerate(sessions):
        year = session.get("year", "Unknown year")
        meeting_name = session.get("meeting_name", "Unknown meeting")
        session_name = session.get("session_name", "Unknown session")
        country_name = session.get("country_name", "Unknown country")
        session_key = session.get("session_key", "Unknown key")

        print(
            f"{i}: {year} {meeting_name} - {session_name} "
            f"({country_name}) | session_key {session_key}"
        )

    while True:
        try:
            choice = int(input("\nEnter the number of the session you want: "))
            if 0 <= choice < len(sessions):
                return sessions[choice]
            print("Please enter a valid number from the list.")
        except ValueError:
            print("Please enter a whole number.")


def choose_driver(drivers):
    print("\nAvailable drivers:")
    for i, driver in enumerate(drivers):
        print(f"{i}: {driver['full_name']} ({driver['driver_number']})")

    while True:
        try:
            choice = int(input("\nEnter the number of the driver you want: "))
            if 0 <= choice < len(drivers):
                return drivers[choice]
            print("Please enter a valid number from the list.")
        except ValueError:
            print("Please enter a whole number.")


def replay_car_data(car_data, points=REPLAY_POINTS, delay=DELAY_SECONDS):
    if not isinstance(car_data, list) or len(car_data) == 0:
        print("No usable telemetry data returned.")
        return

    session_start_time = datetime.fromisoformat(car_data[0]["date"].replace("Z", ""))

    filtered_data = []

    for point in car_data:
        point_time = datetime.fromisoformat(point["date"].replace("Z", ""))
        elapsed_seconds = (point_time - session_start_time).total_seconds()

        if elapsed_seconds >= START_OFFSET_SECONDS:
            filtered_data.append((point, elapsed_seconds))

    if len(filtered_data) == 0:
        print("No telemetry points found after applying the 15-minute start offset.")
        return

    print(f"\nReplaying {min(points, len(filtered_data))} telemetry points...\n")

    for point, elapsed_seconds in filtered_data[:points]:
        hours = int(elapsed_seconds // 3600)
        minutes = int((elapsed_seconds % 3600) // 60)
        seconds = int(elapsed_seconds % 60)
        formatted_time = f"{hours:02}:{minutes:02}:{seconds:02}"

        speed = point.get("speed", "N/A")
        throttle = point.get("throttle", "N/A")
        brake = point.get("brake", "N/A")
        gear = point.get("n_gear", "N/A")
        rpm = point.get("rpm", "N/A")

        print(
            f"Time: {formatted_time} | "
            f"Speed: {speed:>3} km/h | "
            f"Throttle: {throttle:>3} | "
            f"Brake: {brake:>3} | "
            f"Gear: {gear} | "
            f"RPM: {rpm}"
        )

        time.sleep(delay)


def main():
    print("Fetching sessions...")
    sessions = get_sessions()

    selected_session = choose_session(sessions)
    if selected_session is None:
        return

    session_key = selected_session["session_key"]
    year = selected_session.get("year", "Unknown year")
    meeting_name = selected_session.get("meeting_name", "Unknown meeting")
    session_name = selected_session.get("session_name", "Unknown session")

    print(f"\nSelected session: {year} {meeting_name} - {session_name}")
    print(f"Session key: {session_key}")

    drivers = get_drivers(session_key)
    selected_driver = choose_driver(drivers)

    driver_number = selected_driver["driver_number"]
    print(f"\nSelected driver: {selected_driver['full_name']}")

    car_data = get_car_data(session_key, driver_number)
    replay_car_data(car_data)


if __name__ == "__main__":
    main()