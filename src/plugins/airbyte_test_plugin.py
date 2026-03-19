from airflow.hooks.base import BaseHook
import requests

class AirbyteHookWithTest(BaseHook):
    conn_name_attr = 'airbyte_conn_id'
    default_conn_name = 'airbyte_default'
    conn_type = 'airbyte'
    hook_name = 'Airbyte Hook With Test'

    def __init__(self, airbyte_conn_id='airbyte_default'):
        super().__init__()
        self.airbyte_conn_id = airbyte_conn_id

    def get_conn(self):
        """
        Build base URL cho Airbyte server từ Airflow Connection:

        - Nếu host đã bao gồm schema (http/https) thì trả nguyên.
        - Nếu host không có schema, dùng conn.schema (mặc định 'http').
        - Nếu có port và host chưa chứa ':port' thì thêm port.
        """
        conn = self.get_connection(self.airbyte_conn_id)

        host = (conn.host or "").strip()
        port = conn.port
        schema = (conn.schema or "http").strip()

        # Nếu host đã bao gồm schema (vd: http://172.17.90.120:8000) thì dùng nguyên
        if host.startswith("http://") or host.startswith("https://"):
            base = host
        else:
            base = host
            # Nếu có port và host chưa chứa ':port' thì thêm port
            if port and f":{port}" not in host:
                base = f"{host}:{port}"
            base = f"{schema}://{base}"

        return base

    def test_connection(self):
        """This is the key function Airflow UI will call."""
        try:
            base_url = self.get_conn()
            r = requests.get(f"{base_url}/api/v1/health", timeout=5)
            if r.status_code == 200:
                return True, "Connection successful"
            else:
                return False, f"Failed with status {r.status_code}"
        except Exception as e:
            return False, str(e)
