from datetime import datetime
import os
import requests
import time


API_URL = os.environ.get("AIRBYTE_API_URL", "")
AIRBYTE_USER = os.environ.get("AIRBYTE_BASIC_USER", "")
AIRBYTE_PASS = os.environ.get("AIRBYTE_BASIC_PASSWORD", "")

def wait_until_last_sync_success(max_wait_minutes=30, poll_interval_seconds=30):
    """
    Liên tục check API cho đến khi last job có status = 'succeeded'
    hoặc hết thời gian chờ (max_wait_minutes)
    """
    if not API_URL:
        raise RuntimeError("AIRBYTE_API_URL environment variable is not set")

    deadline = time.time() + max_wait_minutes * 60

    while time.time() < deadline:
        auth = (AIRBYTE_USER, AIRBYTE_PASS) if AIRBYTE_USER else None
        response = requests.get(API_URL, auth=auth)

        response.raise_for_status()
        data = response.json()

        if not data.get("data"):
            raise AirflowFailException("No jobs found for this connection.")

        # last_job = sorted(data["data"], key=lambda x: x["jobId"], reverse=True)[0]
        # status = last_job.get("status")
        last_job = data["data"][0]  # Assuming the first job is the most recent
        status = last_job.get("status")
        print(f"Checking last job... ID: {last_job['jobId']}, Status: {status}")

        if status == "succeeded":
            print("✅ Last sync succeeded.")
            return  # Kết thúc task khi thành công

        print(f"⏳ Last sync not succeeded yet (status: {status}). Waiting {poll_interval_seconds} seconds...")
        time.sleep(poll_interval_seconds)

if __name__ == "__main__":
    wait_until_last_sync_success()
