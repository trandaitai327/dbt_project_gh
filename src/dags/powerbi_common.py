from airflow.exceptions import AirflowFailException
from airflow.models import Variable
import os
import re
import time
import requests
import pendulum


# Default Power BI Credentials (can be overridden by Airflow Variables or environment variables)
DEFAULT_POWER_BI_TENANT_ID = "9f099471-0720-426f-8f6c-52c1778c5d1e"
DEFAULT_POWER_BI_CLIENT_ID = "5b90edb8-a041-4c65-b72d-f92fbe843c85"
DEFAULT_POWER_BI_CLIENT_SECRET = "das8Q~.cPBPSodewUX7DtGjIlmSZbt0cF18.ebrD"

# Telegram Configuration
DEFAULT_TELEGRAM_BOT_TOKEN = "8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY"


def get_powerbi_credentials():
    """Get Power BI credentials from Airflow Variables or environment variables or defaults."""
    tenant_id = Variable.get(
        "POWER_BI_TENANT_ID",
        default_var=os.getenv("POWER_BI_TENANT_ID", DEFAULT_POWER_BI_TENANT_ID),
    )
    client_id = Variable.get(
        "POWER_BI_CLIENT_ID",
        default_var=os.getenv("POWER_BI_CLIENT_ID", DEFAULT_POWER_BI_CLIENT_ID),
    )
    client_secret = Variable.get(
        "POWER_BI_CLIENT_SECRET",
        default_var=os.getenv(
            "POWER_BI_CLIENT_SECRET", DEFAULT_POWER_BI_CLIENT_SECRET
        ),
    )
    return tenant_id, client_id, client_secret


def send_telegram_notification(context, status: str = "success"):
    """
    Send Telegram notification when DAG succeeds or fails.

    Args:
        context: Airflow context dictionary
        status: "success" or "failure"
    """
    try:
        # Get Telegram credentials
        bot_token = Variable.get(
            "TELEGRAM_BOT_TOKEN",
            default_var=os.getenv("TELEGRAM_BOT_TOKEN", DEFAULT_TELEGRAM_BOT_TOKEN),
        )

        # Choose chat_id based on status
        if status == "success":
            chat_id = Variable.get(
                "TELEGRAM_SUCCESS_GROUP_CHAT_ID",
                default_var=os.getenv("TELEGRAM_SUCCESS_GROUP_CHAT_ID", None),
            )
            if not chat_id:
                chat_id = Variable.get("TELEGRAM_GROUP_CHAT_ID", default_var=None)
            if not chat_id:
                chat_id = Variable.get(
                    "TELEGRAM_CHAT_ID",
                    default_var=os.getenv("TELEGRAM_CHAT_ID", None),
                )
        else:
            chat_id = Variable.get(
                "TELEGRAM_FAILED_CHAT_ID",
                default_var=os.getenv("TELEGRAM_FAILED_CHAT_ID", None),
            )
            if not chat_id:
                chat_id = Variable.get(
                    "TELEGRAM_CHAT_ID",
                    default_var=os.getenv("TELEGRAM_CHAT_ID", None),
                )
            if not chat_id:
                chat_id = Variable.get("TELEGRAM_GROUP_CHAT_ID", default_var=None)

        if not chat_id:
            print(
                f"WARNING: No Telegram chat ID configured for status='{status}'. "
                "Skipping Telegram notification."
            )
            return

        # Convert chat_id to string (Telegram API accepts both string and integer)
        chat_id = str(chat_id)

        # Log which chat ID is being used
        chat_type = "GROUP" if chat_id.startswith("-") else "PRIVATE"
        print(f"Telegram notification target: {chat_type} chat (ID: {chat_id})")

        # Warn if using private chat instead of group
        if not chat_id.startswith("-"):
            print(
                "WARNING: Using PRIVATE chat ID. For group notifications, use GROUP chat ID (negative number)."
            )

        # Get DAG run information
        dag_run = context.get("dag_run")
        task_instance = context.get("task_instance")
        dag_id = context.get("dag").dag_id if context.get("dag") else "Unknown"
        execution_date = dag_run.execution_date if dag_run else None

        # Format execution date (Asia/Ho_Chi_Minh)
        if execution_date:
            exec_date_vn = pendulum.instance(execution_date).in_timezone(
                "Asia/Ho_Chi_Minh"
            )
            exec_date_str = exec_date_vn.strftime("%Y-%m-%d %H:%M:%S UTC+7")
        else:
            exec_date_str = "N/A"

        # Build message based on status
        if status == "success":
            emoji = "✅"
            status_text = "THÀNH CÔNG"
            message = f"""{emoji} <b>Pipeline - {status_text}</b>

<b>DAG:</b> {dag_id}
<b>Execution Date:</b> {exec_date_str}
<b>Status:</b> Tất cả tasks đã hoàn thành thành công

Pipeline đã chạy xong và Power BI dataset đã được refresh."""
        else:
            emoji = "❌"
            status_text = "THẤT BẠI"
            failed_task = task_instance.task_id if task_instance else "Unknown"

            # Try to get error message from context
            error_message = "Unknown error"

            if context.get("exception"):
                exc = context["exception"]
                if isinstance(exc, Exception):
                    error_message = str(exc)
                elif isinstance(exc, dict):
                    error_message = str(exc.get("exception", exc))
                else:
                    error_message = str(exc)
            elif task_instance:
                try:
                    if hasattr(task_instance, "exception") and task_instance.exception:
                        error_message = str(task_instance.exception)
                except Exception:
                    pass

            # Truncate error message if too long
            error_message = str(error_message)[:500]

            message = f"""{emoji} <b>Pipeline {status_text}</b>

<b>DAG:</b> {dag_id}
<b>Execution Date:</b> {exec_date_str}
<b>Failed Task:</b> {failed_task}
<b>Error:</b> {error_message}

Vui lòng kiểm tra logs trong Airflow để biết thêm chi tiết."""

        # Send message via Telegram Bot API
        telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
        }

        print(f"Sending Telegram notification ({status})...")
        response = requests.post(telegram_url, json=payload, timeout=20)
        response.raise_for_status()

        result = response.json()
        if result.get("ok"):
            print(f"Telegram notification sent successfully ({status})")
        else:
            print(
                f"Telegram API returned error: {result.get('description', 'Unknown error')}"
            )

    except requests.exceptions.RequestException as e:
        print(f"Failed to send Telegram notification: {str(e)}")
        # Don't raise exception - notification failure shouldn't break the DAG
    except Exception as e:
        print(f"Unexpected error sending Telegram notification: {str(e)}")
        # Don't raise exception - notification failure shouldn't break the DAG


def on_dag_success(context):
    """Callback function when DAG succeeds."""
    print("=" * 70)
    print("DAG SUCCESS CALLBACK TRIGGERED - Sending success notification")
    print("=" * 70)
    send_telegram_notification(context, status="success")


def on_dag_failure(context):
    """Callback function when DAG or any task fails."""
    print("=" * 70)
    print("DAG/TASK FAILURE CALLBACK TRIGGERED - Sending failure notification")
    print("=" * 70)
    try:
        send_telegram_notification(context, status="failure")
    except Exception as e:
        # Log error but don't raise to avoid infinite loop
        print(f"Error in on_dag_failure callback: {str(e)}")


def refresh_powerbi_dataset(workspace_id: str, dataset_id: str, **context):
    """
    Authenticates with Azure AD and refreshes the Power BI dataset, then polls
    until the refresh is completed or failed.

    This is a reusable helper that can be called from any DAG.
    """
    # Lấy execution time & run_type để có thể phân biệt scheduled vs manual nếu cần sau này
    execution_date = context.get("logical_date") or context.get("execution_date")
    dag_run = context.get("dag_run")
    run_type = getattr(dag_run, "run_type", None)
    print(f"Power BI refresh - run_type={run_type}, execution_date={execution_date}")

    # Timeout settings (in seconds) - increased for slow SSL handshake
    DEFAULT_REQUEST_TIMEOUT = 120  # 2 minutes - increased due to SSL handshake delays
    REQUEST_TIMEOUT = int(
        Variable.get(
            "POWER_BI_REQUEST_TIMEOUT", default_var=str(DEFAULT_REQUEST_TIMEOUT)
        )
    )

    # Retry settings
    MAX_RETRIES = 3
    RETRY_DELAY = 5  # seconds between retries
    MAX_429_RETRIES = int(Variable.get("POWER_BI_429_MAX_RETRIES", default_var="2"))
    DEFAULT_429_WAIT_SECONDS = int(
        Variable.get("POWER_BI_429_DEFAULT_WAIT_SECONDS", default_var="120")
    )

    def make_request_with_retry(url, method="POST", **kwargs):
        """Make HTTP request with retry logic"""
        last_error = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                print(f"  Attempt {attempt}/{MAX_RETRIES}...")
                if method.upper() == "POST":
                    response = requests.post(url, timeout=REQUEST_TIMEOUT, **kwargs)
                else:
                    response = requests.get(url, timeout=REQUEST_TIMEOUT, **kwargs)
                return response
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                last_error = e
                if attempt < MAX_RETRIES:
                    print(f"  Attempt {attempt} failed: {str(e)}")
                    print(f"  Retrying in {RETRY_DELAY} seconds...")
                    time.sleep(RETRY_DELAY)
                else:
                    print(f"  All {MAX_RETRIES} attempts failed")
                    raise
        raise last_error

    def get_rate_limit_wait_seconds(response: requests.Response) -> int:
        """
        Determine wait time for HTTP 429 using Retry-After header
        or fallback to message parsing/default.
        """
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return max(1, int(float(retry_after)))
            except ValueError:
                pass

        message = ""
        try:
            message = response.json().get("message", "")
        except Exception:
            message = response.text or ""

        match = re.search(r"Retry in\s+(\d+)\s+seconds", message, re.IGNORECASE)
        if match:
            return max(1, int(match.group(1)))

        return DEFAULT_429_WAIT_SECONDS

    # Thời gian tối đa chờ và chu kỳ poll có thể cấu hình qua Variable
    DEFAULT_REFRESH_WAIT_TIMEOUT = 60 * 60  # 60 phút
    REFRESH_WAIT_TIMEOUT = int(
        Variable.get(
            "POWER_BI_REFRESH_WAIT_TIMEOUT",
            default_var=str(DEFAULT_REFRESH_WAIT_TIMEOUT),
        )
    )
    POLL_INTERVAL = int(
        Variable.get(
            "POWER_BI_REFRESH_POLL_INTERVAL",
            default_var="30",  # 30 giây
        )
    )

    def get_latest_refresh_status(
        base_url: str,
        workspace_id: str,
        dataset_id: str,
        access_token: str,
    ):
        """
        Lấy thông tin lần refresh mới nhất của dataset.

        Returns:
            (status, start_time_dt, end_time_dt, refresh_id) hoặc (None, None, None, None) nếu không có dữ liệu.
        """
        status_url = (
            f"{base_url}/groups/{workspace_id}/datasets/"
            f"{dataset_id}/refreshes?$top=1"
        )
        try:
            resp = make_request_with_retry(
                status_url,
                method="GET",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            resp.raise_for_status()
        except Exception as e:
            print(
                f"Error while calling Power BI refresh status API: {str(e)}"
            )
            return None, None, None, None

        data = resp.json()
        refreshes = data.get("value", [])
        if not refreshes:
            return None, None, None, None

        latest = refreshes[0]
        status = latest.get("status")
        refresh_id = latest.get("id")
        end_time_str = latest.get("endTime")
        start_time_str = latest.get("startTime")

        try:
            end_time_dt = pendulum.parse(end_time_str) if end_time_str else None
        except Exception:
            end_time_dt = None

        try:
            start_time_dt = pendulum.parse(start_time_str) if start_time_str else None
        except Exception:
            start_time_dt = None

        return status, start_time_dt, end_time_dt, refresh_id

    def wait_for_powerbi_refresh_completion(
        base_url: str,
        workspace_id: str,
        dataset_id: str,
        access_token: str,
        start_after: pendulum.DateTime,
        timeout: int,
        poll_interval: int,
    ) -> bool:
        """
        Poll trạng thái refresh Power BI dataset đến khi hoàn tất hoặc timeout.

        Chỉ coi là hoàn tất cho các refresh có endTime >= start_after (để tránh nhầm với refresh cũ).

        Return:
            True  - nếu tìm thấy refresh Completed/Succeeded mới (endTime >= start_after).
            False - nếu timeout hoặc refresh Failed/Cancelled.
        """
        print(
            f"Start polling Power BI refresh status "
            f"(timeout = {timeout}s, interval = {poll_interval}s)..."
        )

        start_ts = time.time()
        last_status = None

        while True:
            elapsed = time.time() - start_ts
            if elapsed > timeout:
                msg = (
                    f"Timeout after {timeout} seconds waiting for Power BI refresh "
                    f"to complete. Last known status: {last_status}"
                )
                print(msg)
                return False

            status, start_dt, end_dt, refresh_id = get_latest_refresh_status(
                base_url=base_url,
                workspace_id=workspace_id,
                dataset_id=dataset_id,
                access_token=access_token,
            )

            last_status = status

            if status is None:
                print("No refresh info returned from Power BI, waiting more...")
                time.sleep(poll_interval)
                continue

            # Bỏ qua các refresh cũ (kết thúc trước thời điểm chúng ta bắt đầu quan tâm)
            if end_dt and end_dt < start_after:
                print(
                    "Found Completed refresh but endTime belongs to an old refresh "
                    f"(endTime={end_dt.to_iso8601_string()}, "
                    f"start_after={start_after.to_iso8601_string()}) => wait more..."
                )
                time.sleep(poll_interval)
                continue

            print(
                f"  Refresh ID: {refresh_id}, status: {status}, "
                f"startTime: {start_dt}, endTime: {end_dt}"
            )

            if status in ("Completed", "Succeeded"):
                print("Power BI dataset refresh COMPLETED successfully.")
                return True

            if status in ("Failed", "Cancelled"):
                msg = (
                    f"Power BI dataset refresh FAILED/CANCELLED. "
                    f"Status: {status}, refreshId: {refresh_id}"
                )
                print(msg)
                return False

            print(
                f"  Current status: {status}, sleeping {poll_interval}s before next check..."
            )
            time.sleep(poll_interval)

    try:
        # Get credentials
        print("Step 1: Getting Power BI credentials...")
        tenant_id, client_id, client_secret = get_powerbi_credentials()

        # Validate credentials
        if not tenant_id or not client_id or not client_secret:
            error_msg = (
                "Power BI credentials are missing. Please set POWER_BI_TENANT_ID, "
                "POWER_BI_CLIENT_ID, and POWER_BI_CLIENT_SECRET in Airflow Variables or environment variables."
            )
            print(error_msg)
            raise AirflowFailException(error_msg)

        print(f"Step 2: Credentials retrieved. Tenant ID: {tenant_id[:8]}...")

        # Step 1: Get Azure AD access token
        token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"

        token_data = {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": "https://analysis.windows.net/powerbi/api/.default",
        }

        print(f"Step 3: Authenticating with Azure AD at {token_url}...")
        print(
            f"Step 3: Request timeout set to {REQUEST_TIMEOUT} seconds (max {MAX_RETRIES} retries)..."
        )
        print("Step 3: Note: SSL handshake may take time due to network/firewall...")

        try:
            token_response = make_request_with_retry(
                token_url,
                method="POST",
                data=token_data,
            )
            print(
                f"Step 3: Received response with status code: {token_response.status_code}"
            )
            token_response.raise_for_status()
        except requests.exceptions.Timeout:
            error_msg = (
                f"Timeout after {REQUEST_TIMEOUT} seconds (after {MAX_RETRIES} retries) "
                "while authenticating with Azure AD."
            )
            error_msg += "\n  Possible causes:"
            error_msg += "\n    - Firewall/network blocking SSL handshake"
            error_msg += "\n    - Network latency issues"
            error_msg += "\n    - SSL inspection by corporate proxy"
            error_msg += (
                f"\n  Solution: Increase POWER_BI_REQUEST_TIMEOUT Airflow Variable (current: {REQUEST_TIMEOUT}s)"
            )
            print(error_msg)
            raise AirflowFailException(error_msg)
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection error while authenticating with Azure AD: {str(e)}"
            error_msg += "\n  Check network connectivity and firewall settings."
            error_msg += "\n  Ensure login.microsoftonline.com is accessible."
            print(error_msg)
            raise AirflowFailException(error_msg)

        access_token = token_response.json()["access_token"]
        print("Step 4: Successfully obtained access token")

        # Step 2: Refresh Power BI dataset
        base_url = "https://api.powerbi.com/v1.0/myorg"
        refresh_url = (
            f"{base_url}/groups/{workspace_id}/datasets/{dataset_id}/refreshes"
        )

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        # PRE-CHECK: nếu dataset đang refresh thì đợi cho đến khi xong, không trigger mới
        print("Checking if dataset is currently refreshing...")
        now_utc = pendulum.now("UTC")
        status, start_dt, end_dt, refresh_id = get_latest_refresh_status(
            base_url=base_url,
            workspace_id=workspace_id,
            dataset_id=dataset_id,
            access_token=access_token,
        )

        if status and status not in ("Completed", "Succeeded", "Failed", "Cancelled"):
            print(
                "Existing Power BI refresh is in progress "
                f"(id={refresh_id}, status={status}). Waiting for it to complete..."
            )
            ok = wait_for_powerbi_refresh_completion(
                base_url=base_url,
                workspace_id=workspace_id,
                dataset_id=dataset_id,
                access_token=access_token,
                start_after=now_utc,
                timeout=REFRESH_WAIT_TIMEOUT,
                poll_interval=POLL_INTERVAL,
            )
            if ok:
                print(
                    "Existing Power BI refresh completed successfully. "
                    "Skip triggering new refresh."
                )
                return {
                    "status": "success",
                    "message": "Existing Power BI dataset refresh completed successfully.",
                    "refresh_id": refresh_id,
                    "startTime": start_dt.to_iso8601_string() if start_dt else None,
                    "endTime": end_dt.to_iso8601_string() if end_dt else None,
                }
            else:
                print(
                    "Existing Power BI refresh did not complete successfully "
                    "(failed or timeout). Will trigger a new refresh."
                )

        # Trigger refresh mới
        refresh_payload = {}  # Empty payload - Power BI will use default behavior

        print(
            f"Step 5: Triggering Power BI dataset refresh for dataset {dataset_id}..."
        )
        print(
            f"Step 5: Request timeout set to {REQUEST_TIMEOUT} seconds (max {MAX_RETRIES} retries)..."
        )
        print(
            "Step 5: HTTP 429 handling enabled "
            f"(max extra retries: {MAX_429_RETRIES}, default wait: {DEFAULT_429_WAIT_SECONDS}s)."
        )

        try:
            refresh_response = None
            for rate_limit_attempt in range(1, MAX_429_RETRIES + 2):
                refresh_response = make_request_with_retry(
                    refresh_url,
                    method="POST",
                    headers=headers,
                    json=refresh_payload,
                )
                print(
                    f"Step 5: Received response with status code: {refresh_response.status_code}"
                )

                if refresh_response.status_code != 429:
                    break

                wait_seconds = get_rate_limit_wait_seconds(refresh_response)
                if rate_limit_attempt > MAX_429_RETRIES:
                    print(
                        "Step 5: Exceeded max HTTP 429 retries while triggering refresh."
                    )
                    refresh_response.raise_for_status()

                print(
                    "Step 5: Power BI API rate limited (429). "
                    f"Waiting {wait_seconds}s before retry "
                    f"({rate_limit_attempt}/{MAX_429_RETRIES + 1})..."
                )
                time.sleep(wait_seconds)

            refresh_response.raise_for_status()
        except requests.exceptions.Timeout:
            error_msg = (
                f"Timeout after {REQUEST_TIMEOUT} seconds (after {MAX_RETRIES} retries) "
                "while refreshing Power BI dataset."
            )
            print(error_msg)
            raise AirflowFailException(error_msg)
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection error while refreshing Power BI dataset: {str(e)}"
            print(error_msg)
            raise AirflowFailException(error_msg)

        print(
            "Step 6: Power BI dataset refresh triggered successfully. "
            f"Status: {refresh_response.status_code}"
        )
        print(f"Step 6: Response: {refresh_response.text}")

        # ========= Bước 3: Poll trạng thái refresh đến khi hoàn tất =========
        # Ghi lại thời điểm bắt đầu trigger để phân biệt với lần refresh mới
        trigger_start_utc = pendulum.now("UTC")

        ok = wait_for_powerbi_refresh_completion(
            base_url=base_url,
            workspace_id=workspace_id,
            dataset_id=dataset_id,
            access_token=access_token,
            start_after=trigger_start_utc,
            timeout=REFRESH_WAIT_TIMEOUT,
            poll_interval=POLL_INTERVAL,
        )

        if not ok:
            msg = (
                "Power BI dataset refresh FAILED/CANCELLED or timed out "
                "while waiting after triggering refresh."
            )
            print(msg)
            raise AirflowFailException(msg)

        # Sau khi helper báo thành công, lấy thông tin refresh mới nhất để trả về
        status, start_dt, end_dt, refresh_id = get_latest_refresh_status(
            base_url=base_url,
            workspace_id=workspace_id,
            dataset_id=dataset_id,
            access_token=access_token,
        )
        return {
            "status": "success",
            "message": "Power BI dataset refresh completed successfully.",
            "refresh_id": refresh_id,
            "startTime": start_dt.to_iso8601_string() if start_dt else None,
            "endTime": end_dt.to_iso8601_string() if end_dt else None,
        }

    except requests.exceptions.RequestException as e:
        error_msg = f"Error refreshing Power BI dataset: {str(e)}"
        if hasattr(e, "response") and e.response is not None:
            error_msg += f" - Response: {e.response.text}"
        print(error_msg)
        raise AirflowFailException(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg)
        raise AirflowFailException(error_msg)


