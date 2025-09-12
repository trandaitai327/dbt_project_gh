from datetime import datetime
import requests
import time


API_URL = "http://172.17.90.120:8000/api/public/v1/jobs?connectionId=81c7af76-b965-4f55-8313-faf6601a919f&orderBy=updatedAt%7CDESC"
#AUTH_CREDENTIALS = ("trandaitai327@gmail.com", "327853T@i")
# headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJodHRwOi8vYWlyYnl0ZS1hYmN0bC1haXJieXRlLXdlYmFwcC1zdmM6ODAiLCJhdWQiOiJhaXJieXRlLXNlcnZlciIsInN1YiI6IjAwMDAwMDAwLTAwMDAtMDAwMC0wMDAwLTAwMDAwMDAwMDAwMCIsImV4cCI6MTc1NTUwMjQ4Miwicm9sZXMiOlsiQVVUSEVOVElDQVRFRF9VU0VSIiwiUkVBREVSIiwiRURJVE9SIiwiQURNSU4iLCJPUkdBTklaQVRJT05fTUVNQkVSIiwiT1JHQU5JWkFUSU9OX1JFQURFUiIsIk9SR0FOSVpBVElPTl9SVU5ORVIiLCJPUkdBTklaQVRJT05fRURJVE9SIiwiT1JHQU5JWkFUSU9OX0FETUlOIiwiV09SS1NQQUNFX1JFQURFUiIsIldPUktTUEFDRV9SVU5ORVIiLCJXT1JLU1BBQ0VfRURJVE9SIiwiV09SS1NQQUNFX0FETUlOIl19.EgD5pXR0x-VagAIi6DNogJHrl2F_tZnDxTqz8V_hz6o"}
def wait_until_last_sync_success(max_wait_minutes=30, poll_interval_seconds=30):
    """
    Liên tục check API cho đến khi last job có status = 'succeeded'
    hoặc hết thời gian chờ (max_wait_minutes)
    """
    deadline = time.time() + max_wait_minutes * 60

    while time.time() < deadline:
        # response = requests.get(API_URL, headers=headers)
        response = requests.get(API_URL, auth=("sevago@sip.com", "sevago"))
        # response = requests.get(API_URL, auth=AUTH_CREDENTIALS)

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
