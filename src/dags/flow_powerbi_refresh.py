from pendulum import datetime
from airflow.decorators import dag
from airflow.operators.python import PythonOperator
from airflow.exceptions import AirflowFailException
from airflow.models import Variable
import requests
import time
import os
from datetime import timedelta
import pendulum


# Power BI Configuration
# Workspace (group) ID from URL:
#   https://app.powerbi.com/groups/974c50a4-a661-4488-a928-50d8c26cfe4e/...
POWER_BI_WORKSPACE_ID = "974c50a4-a661-4488-a928-50d8c26cfe4e"

# Dataset ID from URL:
#   .../datasets/df1cc996-5552-4b8e-bec3-730e868db1f9/details
POWER_BI_DATASET_ID = "df1cc996-5552-4b8e-bec3-730e868db1f9"


# Default Power BI Credentials (reuse from flow_produtivity.py)
DEFAULT_POWER_BI_TENANT_ID = "9f099471-0720-426f-8f6c-52c1778c5d1e"
DEFAULT_POWER_BI_CLIENT_ID = "5b90edb8-a041-4c65-b72d-f92fbe843c85"
DEFAULT_POWER_BI_CLIENT_SECRET = "das8Q~.cPBPSodewUX7DtGjIlmSZbt0cF18.ebrD"


# Telegram Configuration (giống flow_produtivity.py)
# - TELEGRAM_FAILED_CHAT_ID: group nhận thông báo FAILED (ví dụ -5130428131).
# - TELEGRAM_SUCCESS_GROUP_CHAT_ID: group nhận thông báo SUCCESS
#   (ví dụ group mới "Sevago Data Pipeline Operation": https://t.me/+3op6_OrYZ505MDE1).
# - TELEGRAM_CHAT_ID / TELEGRAM_GROUP_CHAT_ID: dùng làm fallback cho legacy config.
DEFAULT_TELEGRAM_BOT_TOKEN = "8564597038:AAG4BU61yo30yHOH4WL9cep5TzLlwLxUEsY"


def send_telegram_notification(context, status: str = "success"):
    """
    Gửi Telegram notification khi DAG thành công hoặc thất bại.
    Ưu tiên dùng TELEGRAM_GROUP_CHAT_ID, fallback sang TELEGRAM_CHAT_ID.
    """
    print(f"[Telegram] send_telegram_notification called with status='{status}'")
    try:
        bot_token = Variable.get(
            "TELEGRAM_BOT_TOKEN",
            default_var=os.getenv("TELEGRAM_BOT_TOKEN", DEFAULT_TELEGRAM_BOT_TOKEN),
        )
        print(f"[Telegram] Bot token retrieved: {bot_token[:10]}...")

        if status == "success":
            chat_id = Variable.get(
                "TELEGRAM_SUCCESS_GROUP_CHAT_ID",
                default_var=os.getenv("TELEGRAM_SUCCESS_GROUP_CHAT_ID", None),
            )
            print(f"[Telegram] TELEGRAM_SUCCESS_GROUP_CHAT_ID = {chat_id}")
            if not chat_id:
                chat_id = Variable.get("TELEGRAM_GROUP_CHAT_ID", default_var=None)
                print(f"[Telegram] Fallback TELEGRAM_GROUP_CHAT_ID = {chat_id}")
            if not chat_id:
                chat_id = Variable.get(
                    "TELEGRAM_CHAT_ID",
                    default_var=os.getenv("TELEGRAM_CHAT_ID", None),
                )
                print(f"[Telegram] Fallback TELEGRAM_CHAT_ID = {chat_id}")
        else:
            # Ưu tiên TELEGRAM_FAILED_CHAT_ID cho lỗi, sau đó fallback về config cũ
            chat_id = Variable.get(
                "TELEGRAM_FAILED_CHAT_ID",
                default_var=os.getenv("TELEGRAM_FAILED_CHAT_ID", None),
            )
            print(f"[Telegram] TELEGRAM_FAILED_CHAT_ID = {chat_id}")
            if not chat_id:
                chat_id = Variable.get(
                    "TELEGRAM_CHAT_ID",
                    default_var=os.getenv("TELEGRAM_CHAT_ID", None),
                )
                print(f"[Telegram] Fallback TELEGRAM_CHAT_ID = {chat_id}")
            if not chat_id:
                chat_id = Variable.get("TELEGRAM_GROUP_CHAT_ID", default_var=None)
                print(f"[Telegram] Fallback TELEGRAM_GROUP_CHAT_ID = {chat_id}")

        if not chat_id:
            print(
                f"[Telegram] WARNING: No Telegram chat ID configured for "
                f"status='{status}'. Skipping Telegram notification for flow_powerbi_refresh."
            )
            print("[Telegram] Available Variables check:")
            print(f"  - TELEGRAM_SUCCESS_GROUP_CHAT_ID: {Variable.get('TELEGRAM_SUCCESS_GROUP_CHAT_ID', default_var='NOT SET')}")
            print(f"  - TELEGRAM_FAILED_CHAT_ID: {Variable.get('TELEGRAM_FAILED_CHAT_ID', default_var='NOT SET')}")
            print(f"  - TELEGRAM_CHAT_ID: {Variable.get('TELEGRAM_CHAT_ID', default_var='NOT SET')}")
            print(f"  - TELEGRAM_GROUP_CHAT_ID: {Variable.get('TELEGRAM_GROUP_CHAT_ID', default_var='NOT SET')}")
            return

        chat_id = str(chat_id)
        chat_type = "GROUP" if chat_id.startswith("-") else "PRIVATE"
        print(f"[Telegram] flow_powerbi_refresh target: {chat_type} chat (ID: {chat_id})")

        dag_run = context.get("dag_run")
        task_instance = context.get("task_instance")
        dag = context.get("dag")

        dag_id = dag.dag_id if dag else "Unknown"
        execution_date = dag_run.execution_date if dag_run else None
        if execution_date:
            # Chuyển sang giờ Việt Nam (UTC+7) cho dễ đọc
            exec_date_vn = pendulum.instance(execution_date).in_timezone("Asia/Ho_Chi_Minh")
            exec_date_str = exec_date_vn.strftime("%Y-%m-%d %H:%M:%S UTC+7")
        else:
            exec_date_str = "N/A"

        if status == "success":
            emoji = "✅"
            status_text = "THÀNH CÔNG"
            message = f"""{emoji} <b>Power BI Refresh {status_text}</b>

<b>DAG:</b> {dag_id}
<b>Execution Date:</b> {exec_date_str}
<b>Status:</b> Dataset đã được refresh thành công (theo kiểm tra từ Power BI API)."""
        else:
            emoji = "❌"
            status_text = "THẤT BẠI"
            failed_task = task_instance.task_id if task_instance else "Unknown"

            error_message = "Unknown error"
            if context.get("exception"):
                try:
                    error_message = str(context["exception"])
                except Exception:
                    pass

            error_message = str(error_message)[:500]

            message = f"""{emoji} <b>Power BI Refresh Dashboard Kế Hoạch Sản Xuất (cũ) - {status_text}</b>

<b>DAG:</b> {dag_id}
<b>Execution Date:</b> {exec_date_str}
<b>Failed Task:</b> {failed_task}
<b>Error:</b> {error_message}

Vui lòng kiểm tra logs trong Airflow để biết thêm chi tiết."""

        telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}

        print(f"[Telegram] Sending notification ({status}) to chat_id={chat_id}...")
        print(f"[Telegram] URL: {telegram_url}")
        print(f"[Telegram] Payload preview: chat_id={chat_id}, message_length={len(message)}")
        
        resp = requests.post(telegram_url, json=payload, timeout=20)
        print(f"[Telegram] Response status code: {resp.status_code}")
        resp.raise_for_status()

        j = resp.json()
        print(f"[Telegram] Response JSON: {j}")
        if j.get("ok"):
            print(f"[Telegram] ✅ Notification sent successfully to chat_id={chat_id}")
        else:
            print(f"[Telegram] ❌ API returned error: {j.get('description')}")

    except requests.exceptions.RequestException as e:
        print(f"[Telegram] ❌ RequestException: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"[Telegram] Response status: {e.response.status_code}")
            print(f"[Telegram] Response text: {e.response.text}")
        import traceback
        print(f"[Telegram] Traceback: {traceback.format_exc()}")
        # Không raise để tránh làm hỏng DAG
    except Exception as e:
        print(f"[Telegram] ❌ Unexpected error: {str(e)}")
        import traceback
        print(f"[Telegram] Traceback: {traceback.format_exc()}")
        # Không raise để tránh làm hỏng DAG


def on_dag_success(context):
    print("=" * 70)
    print("flow_powerbi_refresh - DAG SUCCESS CALLBACK TRIGGERED")
    print("=" * 70)
    send_telegram_notification(context, status="success")


def on_dag_failure(context):
    print("=" * 70)
    print("flow_powerbi_refresh - DAG/TASK FAILURE CALLBACK TRIGGERED")
    print("=" * 70)
    send_telegram_notification(context, status="failure")


def get_powerbi_credentials():
    """
    Lấy thông tin credential Power BI từ Airflow Variables hoặc biến môi trường.

    Ưu tiên:
    - Airflow Variable: POWER_BI_TENANT_ID, POWER_BI_CLIENT_ID, POWER_BI_CLIENT_SECRET
    - Sau đó tới env vars: POWER_BI_TENANT_ID, POWER_BI_CLIENT_ID, POWER_BI_CLIENT_SECRET
    """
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
        default_var=os.getenv("POWER_BI_CLIENT_SECRET", DEFAULT_POWER_BI_CLIENT_SECRET),
    )

    return tenant_id, client_id, client_secret


def refresh_powerbi_dataset(**context):
    """
    Authenticate với Azure AD và trigger refresh dataset Power BI.
    """
    # Lấy execution time (logical_date) để kiểm soát khung giờ VN
    execution_date = context.get("logical_date") or context.get("execution_date")
    dag_run = context.get("dag_run")
    run_type = getattr(dag_run, "run_type", None)

    # Với các run MANUAL / backfill, luôn cho phép refresh (bỏ qua khung giờ)
    is_manual_like = run_type and run_type.lower() != "scheduled"

    if execution_date is None:
        print("Không lấy được logical_date/execution_date từ context, tiếp tục refresh mặc định.")
    else:
        # execution_date là pendulum datetime (đã timezone-aware, thường là UTC)
        vn_time = execution_date.in_timezone("Asia/Ho_Chi_Minh")
        vn_hour = vn_time.hour
        vn_minute = vn_time.minute

        if is_manual_like:
            print(
                f"Run type = {run_type}, execution time (VN) = "
                f"{vn_time.strftime('%Y-%m-%d %H:%M:%S')} => FORCE refresh (bỏ qua khung giờ)."
            )
        else:
            # Danh sách các mốc giờ được phép refresh (giờ VN) cho run scheduled
            allowed_times = {
                (8, 30),
                (10, 0),
                (11, 30),
                (13, 0),
                (14, 30),
                (16, 0),
                (17, 30),
                (19, 0),
                (20, 30),
                (3, 0),
            }

            if (vn_hour, vn_minute) not in allowed_times:
                print(
                    f"[SCHEDULED RUN] Execution time (VN) = "
                    f"{vn_time.strftime('%Y-%m-%d %H:%M:%S')}, "
                    "không nằm trong khung giờ cấu hình => SKIP refresh Power BI."
                )
                return {
                    "status": "skipped",
                    "message": "Outside configured VN refresh window, skip Power BI refresh.",
                    "vn_time": vn_time.isoformat(),
                }

    # Timeout & retry config
    DEFAULT_REQUEST_TIMEOUT = 120  # giây
    REQUEST_TIMEOUT = int(
        Variable.get(
            "POWER_BI_REQUEST_TIMEOUT",
            default_var=str(DEFAULT_REQUEST_TIMEOUT),
        )
    )

    MAX_RETRIES = 3
    RETRY_DELAY = 5  # giây giữa các lần retry

    def make_request_with_retry(url, method="POST", **kwargs):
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

    try:
        # Bước 1: Lấy credential
        print("Step 1: Getting Power BI credentials...")
        tenant_id, client_id, client_secret = get_powerbi_credentials()
        print(f"Step 2: Credentials retrieved. Tenant ID: {tenant_id[:8]}...")

        # Bước 2: Lấy access token từ Azure AD
        token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
        token_data = {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": "https://analysis.windows.net/powerbi/api/.default",
        }

        # Ghi nhận thời điểm bắt đầu trigger (UTC) để phân biệt với các lần refresh cũ
        trigger_start_utc = pendulum.now("UTC")

        print(f"Step 3: Authenticating with Azure AD at {token_url}...")
        print(f"Step 3: Request timeout = {REQUEST_TIMEOUT}s, max retries = {MAX_RETRIES}")

        try:
            token_response = make_request_with_retry(
                token_url,
                method="POST",
                data=token_data,
            )
            print(f"Step 3: Received response with status code: {token_response.status_code}")
            token_response.raise_for_status()
        except requests.exceptions.Timeout:
            error_msg = (
                f"Timeout sau {REQUEST_TIMEOUT} giây (sau {MAX_RETRIES} lần retry) khi auth với Azure AD."
            )
            print(error_msg)
            raise AirflowFailException(error_msg)
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Lỗi kết nối khi auth với Azure AD: {str(e)}"
            print(error_msg)
            raise AirflowFailException(error_msg)

        access_token = token_response.json()["access_token"]
        print("Step 4: Lấy access token thành công")

        # Bước 3: Trigger refresh dataset Power BI
        base_url = "https://api.powerbi.com/v1.0/myorg"
        refresh_url = (
            f"{base_url}/groups/{POWER_BI_WORKSPACE_ID}/datasets/{POWER_BI_DATASET_ID}/refreshes"
        )

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        refresh_payload = {}  # để trống, dùng default behavior

        print(f"Step 5: Trigger Power BI dataset refresh cho dataset {POWER_BI_DATASET_ID}...")
        print(f"Step 5: Request timeout = {REQUEST_TIMEOUT}s, max retries = {MAX_RETRIES}")

        try:
            refresh_response = make_request_with_retry(
                refresh_url,
                method="POST",
                headers=headers,
                json=refresh_payload,
            )
            print(f"Step 5: Received response with status code: {refresh_response.status_code}")
            refresh_response.raise_for_status()
        except requests.exceptions.Timeout:
            error_msg = (
                f"Timeout sau {REQUEST_TIMEOUT} giây (sau {MAX_RETRIES} lần retry) khi refresh dataset Power BI."
            )
            print(error_msg)
            raise AirflowFailException(error_msg)
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Lỗi kết nối khi refresh dataset Power BI: {str(e)}"
            print(error_msg)
            raise AirflowFailException(error_msg)

        print(
            f"Step 6: Trigger Power BI dataset refresh thành công. "
            f"Status: {refresh_response.status_code}"
        )
        print(f"Step 6: Response: {refresh_response.text}")

        # Bước 4: Poll trạng thái refresh cho đến khi thành công/thất bại
        # Thời gian tối đa chờ: 30 phút (có thể override qua Variable)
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

        print(
            f"Step 7: Bắt đầu poll trạng thái refresh (timeout = {REFRESH_WAIT_TIMEOUT}s, "
            f"poll mỗi {POLL_INTERVAL}s)..."
        )

        start_time = time.time()
        last_status = None

        while True:
            elapsed = time.time() - start_time
            if elapsed > REFRESH_WAIT_TIMEOUT:
                msg = (
                    f"Timeout sau {REFRESH_WAIT_TIMEOUT} giây khi chờ Power BI refresh hoàn thành. "
                    f"Trạng thái cuối cùng: {last_status}"
                )
                print(msg)
                raise AirflowFailException(msg)

            # Gọi API lấy danh sách refreshes (top=1, latest)
            status_url = (
                f"{base_url}/groups/{POWER_BI_WORKSPACE_ID}/datasets/"
                f"{POWER_BI_DATASET_ID}/refreshes?$top=1"
            )
            try:
                status_resp = make_request_with_retry(
                    status_url,
                    method="GET",
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                status_resp.raise_for_status()
            except Exception as e:
                print(f"Lỗi khi gọi API get refresh status: {str(e)}")
                # tiếp tục retry đến khi hết timeout tổng
                time.sleep(POLL_INTERVAL)
                continue

            data = status_resp.json()
            refreshes = data.get("value", [])
            if not refreshes:
                print("Không lấy được thông tin refresh nào, chờ thêm...")
                time.sleep(POLL_INTERVAL)
                continue

            latest = refreshes[0]
            last_status = latest.get("status")
            refresh_id = latest.get("id")
            end_time_str = latest.get("endTime")
            start_time_str = latest.get("startTime")

            # Parse thời gian endTime/startTime (ISO8601) nếu có
            try:
                end_time_dt = pendulum.parse(end_time_str) if end_time_str else None
            except Exception:
                end_time_dt = None

            try:
                start_time_dt = pendulum.parse(start_time_str) if start_time_str else None
            except Exception:
                start_time_dt = None

            print(
                f"  Refresh ID: {refresh_id}, status: {last_status}, "
                f"startTime: {start_time_str}, endTime: {end_time_str}"
            )

            if last_status in ("Completed", "Succeeded"):
                # Nếu Completed nhưng thời gian kết thúc < thời điểm trigger,
                # nhiều khả năng đây là kết quả của lần refresh cũ -> tiếp tục chờ.
                if end_time_dt and end_time_dt < trigger_start_utc:
                    print(
                        "  Status Completed nhưng endTime thuộc lần refresh cũ "
                        f"(endTime={end_time_dt.to_iso8601_string()}, "
                        f"trigger_start={trigger_start_utc.to_iso8601_string()}) => chờ thêm..."
                    )
                    time.sleep(POLL_INTERVAL)
                    continue

                print("Step 8: Power BI dataset refresh COMPLETED thành công.")
                return {
                    "status": "success",
                    "message": "Power BI dataset refresh completed successfully.",
                    "refresh_id": refresh_id,
                    "startTime": start_time_str,
                    "endTime": end_time_str,
                }
            if last_status in ("Failed", "Cancelled"):
                msg = (
                    f"Power BI dataset refresh FAILED/CANCELLED. "
                    f"Status: {last_status}, refreshId: {refresh_id}"
                )
                print(msg)
                raise AirflowFailException(msg)

            # Nếu vẫn đang InProgress/Unknown => đợi rồi poll lại
            print(f"  Trạng thái hiện tại: {last_status}, chờ {POLL_INTERVAL}s rồi kiểm tra lại...")
            time.sleep(POLL_INTERVAL)

    except requests.exceptions.RequestException as e:
        error_msg = f"Error khi refresh Power BI dataset: {str(e)}"
        if hasattr(e, "response") and e.response is not None:
            error_msg += f" - Response: {e.response.text}"
        print(error_msg)
        raise AirflowFailException(error_msg)
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg)
        import traceback

        print(f"Traceback: {traceback.format_exc()}")
        raise AirflowFailException(error_msg)


@dag(
    dag_id="flow_powerbi_refresh_dashboard_khsx",
    # Bắt đầu từ 01:30 UTC (08:30 VN) để canh chu kỳ 90 phút cho chuẩn.
    start_date=datetime(2025, 12, 5, 1, 30),
    # Airflow: dùng timedelta để schedule mỗi 90 phút.
    # Bên trong task sẽ kiểm tra giờ VN, nếu không trùng
    # một trong các mốc yêu cầu thì SKIP không gọi Power BI.
    schedule_interval=timedelta(minutes=90),
    tags=["powerbi"],
    catchup=False,
    # Không dùng DAG-level callbacks để tránh duplicate
    # (vì chỉ có 1 task, task success/fail = DAG success/fail)
    # Callbacks sẽ được gọi ở task-level để gửi ngay khi task xong
)
def powerbi_refresh_only():
    """
    DAG chỉ có 1 job: refresh Power BI dataset
    """

    refresh_task = PythonOperator(
        task_id="refresh_powerbi_dataset",
        python_callable=refresh_powerbi_dataset,
        # Gửi thông báo ngay khi task success/fail, không đợi DAG-level callback
        on_success_callback=on_dag_success,
        on_failure_callback=on_dag_failure,
    )

    refresh_task


powerbi_refresh_only_dag = powerbi_refresh_only()


