import os
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

# Load the app .env file
load_dotenv("../app/.env")

AUTH0_DOMAIN = os.getenv("AUTH0_DOMAIN")
AUTH0_AUDIENCE = os.getenv("AUTH0_AUDIENCE")
BASE_URL = os.getenv("BASE_URL")

# Use separate M2M credentials
M2M_CLIENT_ID = os.getenv("M2M_CLIENT_ID")
M2M_CLIENT_SECRET = os.getenv("M2M_CLIENT_SECRET")


def ts():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_m2m_token():
    print(f"[{ts()}] Requesting short-lived M2M access token...")

    response = requests.post(
        f"https://{AUTH0_DOMAIN}/oauth/token",
        json={
            "client_id": M2M_CLIENT_ID,
            "client_secret": M2M_CLIENT_SECRET,
            "audience": AUTH0_AUDIENCE,
            "grant_type": "client_credentials",
        },
        timeout=15,
    )

    print(f"[{ts()}] Token endpoint status: {response.status_code}")

    if response.status_code != 200:
        print("Token request failed:")
        print(response.text)
        raise SystemExit(1)

    data = response.json()

    print(f"[{ts()}] M2M token received successfully.")
    print(f"[{ts()}] expires_in = {data.get('expires_in')} seconds")

    return data["access_token"], int(data.get("expires_in", 60))


def call_chat(token, label):
    print()
    print(f"[{ts()}] {label}")

    response = requests.get(
        f"{BASE_URL}/chat",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=15,
    )

    print(f"[{ts()}] HTTP {response.status_code}")

    try:
        print("Response:", response.json())
    except Exception:
        print("Response:", response.text)

    return response.status_code


def main():
    print("=" * 65)
    print("SecureNova M2M Short-Lived Credential Rotation Test")
    print("=" * 65)

    token, expires_in = get_m2m_token()

    first_status = call_chat(
        token,
        "Calling /chat using the fresh M2M token..."
    )

    if first_status != 200:
        print()
        print("Fresh-token test failed. Stop and fix this before expiry test.")
        return

    # Wait slightly longer than the token lifetime
    wait_time = expires_in + 5

    print()
    print(f"[{ts()}] Waiting {wait_time} seconds for token expiry...")

    for remaining in range(wait_time, 0, -10):
        print(f"[{ts()}] Approximately {remaining} seconds remaining...")
        time.sleep(min(10, remaining))

    print()
    print(f"[{ts()}] Replaying THE SAME expired M2M token...")

    second_status = call_chat(
        token,
        "Expired-token replay against /chat..."
    )

    print()
    print("=" * 65)

    if first_status == 200 and second_status == 401:
        print("RESULT: PASS")
        print("Fresh token -> 200 OK")
        print("Expired replay -> 401 Unauthorized")
    else:
        print("RESULT: FAIL")
        print(f"Fresh token status: {first_status}")
        print(f"Expired token status: {second_status}")

    print("=" * 65)


if __name__ == "__main__":
    main()