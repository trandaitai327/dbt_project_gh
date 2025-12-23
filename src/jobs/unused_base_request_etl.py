"""
Request ETL - Transform and Load to Postgres
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from sqlalchemy import create_engine, text
from airflow.hooks.base import BaseHook

logger = logging.getLogger(__name__)


class RequestETL:
    """ETL logic for Request data."""
    
    def __init__(self, postgres_conn_id: str = 'postgres_dwh'):
        """
        Initialize ETL with Postgres connection.
        
        Args:
            postgres_conn_id: Airflow connection ID
        """
        self.conn_id = postgres_conn_id
        self.engine = self._get_engine()
    
    def _get_engine(self):
        """Get SQLAlchemy engine from Airflow connection."""
        try:
            conn = BaseHook.get_connection(self.conn_id)
            connection_uri = (
                f"postgresql://{conn.login}:{conn.password}"
                f"@{conn.host}:{conn.port}/{conn.schema}"
            )
            logger.info(f"=============={connection_uri}")
            return create_engine(connection_uri)
        except Exception as e:
            logger.error(f"Error creating engine: {e}")
            raise
    
    def create_table_if_not_exists(self, schema: str = 'test'):
        """Create requests table if not exists."""
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {schema}.requests (
            id VARCHAR(50) NOT NULL,
            group_id VARCHAR(50) NOT NULL,
            name TEXT,
            status VARCHAR(20),
            username VARCHAR(100),
            created_at TIMESTAMP,
            updated_at TIMESTAMP,
            deadline TIMESTAMP,
            file_count INTEGER DEFAULT 0,
            file_names TEXT,
            file_urls TEXT,
            loaded_at TIMESTAMP DEFAULT NOW(),
            PRIMARY KEY (id, group_id)
        );
        
        CREATE INDEX IF NOT EXISTS idx_requests_updated_at 
        ON {schema}.requests(updated_at);
        
        CREATE INDEX IF NOT EXISTS idx_requests_group_id 
        ON {schema}.requests(group_id);
        """
        
        try:
            with self.engine.begin() as conn:
                conn.execute(text(create_table_sql))
                # conn.commit()
            logger.info("Table created/verified successfully")
        except Exception as e:
            logger.error(f"Error creating table: {e}")
            raise
    
    def create_form_fields_table_if_not_exists(self, schema: str = 'public'):
        """Create table for dynamic form fields."""
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {schema}.request_form_fields (
            id SERIAL PRIMARY KEY,
            request_id VARCHAR(50) NOT NULL,
            group_id VARCHAR(50) NOT NULL,
            field_name VARCHAR(200) NOT NULL,
            field_value TEXT,
            loaded_at TIMESTAMP DEFAULT NOW(),
            FOREIGN KEY (request_id, group_id) 
                REFERENCES {schema}.requests(id, group_id) 
                ON DELETE CASCADE
        );
        
        CREATE INDEX IF NOT EXISTS idx_form_fields_request 
        ON {schema}.request_form_fields(request_id, group_id);
        """
        
        try:
            with self.engine.begin() as conn:
                conn.execute(text(create_table_sql))
                # conn.commit()
            logger.info("Form fields table created/verified successfully")
        except Exception as e:
            logger.error(f"Error creating form fields table: {e}")
            raise
    
    def get_last_created_date(self, group_id: str, schema: str = 'test') -> Optional[str]:
        """
        Get last created date from database.
        
        Returns:
            Date string in dd/mm/YYYY format or None
        """
        query = f"""
        SELECT MAX(created_at) as max_date 
        FROM {schema}.requests 
        WHERE group_id = :group_id
        """
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(
                    text(query), 
                    {"group_id": group_id}
                ).fetchone()
                
                if result and result[0]:
                    max_date = result[0]
                    # Convert to dd/mm/YYYY format for API
                    logger.info(f"========={max_date.strftime('%d/%m/%Y')}")
                    return max_date.strftime('%d/%m/%Y')
                return None
        except Exception as e:
            logger.error(f"Error getting last created date: {e}")
            return None
    
    def transform_data(self, data: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Transform data into DataFrame.
        
        Args:
            data: List of request records
            
        Returns:
            Pandas DataFrame
        """
        if not data:
            logger.warning("No data to transform")
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        
        # Convert date columns
        date_columns = ['created_at', 'updated_at', 'deadline']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Handle missing values
        df = df.fillna({
            'file_names': '',
            'file_urls': '',
            'file_count': 0
        })
        
        logger.info(f"Transformed {len(df)} records")
        return df
    
    def separate_form_fields(
        self, 
        data: List[Dict[str, Any]]
    ) -> tuple[List[Dict], List[Dict]]:
        """
        Separate main data and form fields.
        
        Returns:
            (main_records, form_records)
        """
        main_records = []
        form_records = []
        
        for record in data:
            # Main record
            main_rec = {
                'id': record.get('id'),
                'group_id': record.get('group_id'),
                'name': record.get('name'),
                'status': record.get('status'),
                'username': record.get('username'),
                'created_at': record.get('created_at'),
                'updated_at': record.get('updated_at'),
                'deadline': record.get('deadline'),
                'file_count': record.get('file_count', 0),
                'file_names': record.get('file_names', ''),
                'file_urls': record.get('file_urls', '')
            }
            main_records.append(main_rec)
            
            # Form fields
            for key, value in record.items():
                if key.startswith('form_'):
                    field_name = key.replace('form_', '')
                    form_records.append({
                        'request_id': record.get('id'),
                        'group_id': record.get('group_id'),
                        'field_name': field_name,
                        'field_value': str(value) if value else ''
                    })
        
        return main_records, form_records
    
    def upsert_requests(
        self, 
        data: List[Dict[str, Any]], 
        schema: str = 'test'
    ) -> int:
        """
        Upsert requests into database.
        
        Returns:
            Number of rows affected
        """
        if not data:
            logger.warning("No data to upsert")
            return 0
        
        df = self.transform_data(data)
        if df.empty:
            return 0
        
        # Select only main columns
        main_columns = [
            'id', 'group_id', 'name', 'status', 'username',
            'created_at', 'updated_at', 'deadline',
            'file_count', 'file_names', 'file_urls'
        ]
        df_main = df[[col for col in main_columns if col in df.columns]]
        
        try:
            # Use pandas to_sql with on_conflict
            df_main.to_sql(
                'requests_temp',
                self.engine,
                schema=schema,
                if_exists='replace',
                index=False
            )
            
            # Upsert from temp table
            upsert_sql = f"""
            INSERT INTO {schema}.requests 
            SELECT *, NOW() as loaded_at FROM {schema}.requests_temp
            ON CONFLICT (id, group_id) 
            DO UPDATE SET
                name = EXCLUDED.name,
                status = EXCLUDED.status,
                username = EXCLUDED.username,
                created_at = EXCLUDED.created_at,
                updated_at = EXCLUDED.updated_at,
                deadline = EXCLUDED.deadline,
                file_count = EXCLUDED.file_count,
                file_names = EXCLUDED.file_names,
                file_urls = EXCLUDED.file_urls,
                loaded_at = NOW();
            
            DROP TABLE {schema}.requests_temp;
            """
            
            with self.engine.begin() as conn:
                result = conn.execute(text(upsert_sql))
                # conn.commit()
                rows_affected = result.rowcount
            
            logger.info(f"Upserted {rows_affected} records")
            return rows_affected
        except Exception as e:
            logger.error(f"Error upserting data: {e}")
            raise
    
    def upsert_form_fields(
        self,
        data: List[Dict[str, Any]],
        schema: str = 'public'
    ) -> int:
        """Upsert form fields (delete + insert pattern)."""
        if not data:
            return 0
        
        _, form_records = self.separate_form_fields(data)
        
        if not form_records:
            return 0
        
        try:
            # Get unique request IDs
            request_ids = list(set(
                (r['request_id'], r['group_id']) 
                for r in form_records
            ))
            
            # Delete existing form fields for these requests
            with self.engine.begin() as conn:
                for req_id, grp_id in request_ids:
                    delete_sql = f"""
                    DELETE FROM {schema}.request_form_fields 
                    WHERE request_id = :req_id AND group_id = :grp_id
                    """
                    conn.execute(
                        text(delete_sql), 
                        {"req_id": req_id, "grp_id": grp_id}
                    )
                # conn.commit()
            
            # Insert new form fields
            df_form = pd.DataFrame(form_records)
            df_form.to_sql(
                'request_form_fields',
                self.engine,
                schema=schema,
                if_exists='append',
                index=False
            )
            
            logger.info(f"Upserted {len(form_records)} form field records")
            return len(form_records)
        except Exception as e:
            logger.error(f"Error upserting form fields: {e}")
            raise