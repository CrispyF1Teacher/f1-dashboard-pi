import requests

BASE_URL = "https://api.openf1.org/v1"


def fetch_json(endpoint: str):
    url = f"{BASE_URL}/{endpoint}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def get_sessions():
    return fetch_json("sessions")


def get_drivers(session_key: int):
    return fetch_json(f"drivers?session_key={session_key}")


def get_car_data(session_key: int, driver_number: int):
    return fetch_json(f"car_data?session_key={session_key}&driver_number={driver_number}")