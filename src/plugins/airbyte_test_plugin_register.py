from airflow.plugins_manager import AirflowPlugin
from airbyte_test_plugin import AirbyteHookWithTest

class AirbyteTestPlugin(AirflowPlugin):
    name = "airbyte_test_plugin"
    hooks = [AirbyteHookWithTest]
