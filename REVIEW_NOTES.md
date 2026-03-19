# Code Review Notes - RFM Customer Segmentation

## File 1: `flow_rfm_customer_segmentation.py`

### Critical Issues:
1. **Duplicate imports** - Clean up imports
2. **Duplicate connection** - `trigger_conn_3` and `trigger_conn_7` use same connection_id
3. **Security** - Consider using Airflow Connections for sensitive data

### Improvements:
1. Remove unused imports
2. Fix duplicate connection or remove one
3. Add error handling/retries
4. Use `schedule` instead of deprecated `schedule_interval`
5. Clean up commented code

## File 2: `rfm_customer_segmentation.py`

### Critical Issues:
1. **Security** - Hardcoded DB credentials (line 33)
2. **Performance** - `SELECT *` loads all columns unnecessarily
3. **Error handling** - Missing validation and error handling

### Improvements:
1. Use environment variables or Airflow Connections for DB_URL
2. Remove unused imports
3. Add data validation (empty checks, null handling)
4. Filter data in SQL query instead of pandas
5. Add comprehensive error handling
6. Move magic numbers to config
7. Clean up commented code
8. Add logging for debugging
9. Consider using connection pooling for database

### Suggested Refactoring:
- Extract configuration to separate config file
- Add logging throughout pipeline
- Add unit tests for key functions
- Consider using Airflow's context for date handling instead of hardcoded logic






