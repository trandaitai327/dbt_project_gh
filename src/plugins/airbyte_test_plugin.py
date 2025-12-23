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
        conn = self.get_connection(self.airbyte_conn_id)
        base_url = conn.host
        if not base_url.startswith("http"):
            base_url = f"http://{base_url}"
        return base_url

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
