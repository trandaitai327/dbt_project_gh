"""
API Configuration
Store API credentials and settings (use Airflow Variables in production)
"""

from airflow.models import Variable

# API Settings
API_DOMAIN = Variable.get('request_api_domain', default_var='base.vn')
API_TOKEN = Variable.get('request_api_token', default_var='7115-JYGFGSBLCA2UVMDZYJN6SK3DSJ6L9TG6SV9SM8YXKAXVCHXXA9UGCZMFGJLALAPR-UMWF6KDGBHQR7NEU8U363LYUVRWYA5W9PXDUHXPSU5DV6V2RYWQC9F8AGQLXZV8R')
GROUP_ID = Variable.get('request_group_id', default_var='14569')

# Retry settings
API_TIMEOUT = 30
API_RETRIES = 3
API_RETRY_DELAY = 5  # seconds

# postgres dwh
POSTGRES_CONN_ID = 'postgres_dwh'
DB_SCHEMA = 'test'