#!/bin/bash
# Script monitor Airflow webserver health
# Run this every 5 minutes via cron

LOGFILE="/var/log/airflow_monitor.log"
WEBHOOK_URL="YOUR_TELEGRAM_WEBHOOK_URL"

# Check if webserver is responding
if ! curl -sf http://localhost:7000/health > /dev/null; then
    echo "[$(date)] Airflow webserver NOT responding - Restarting..." >> $LOGFILE

    # Send alert
    curl -s -X POST $WEBHOOK_URL -d "Airflow webserver down - auto-restarting"

    # Restart webserver
    cd /data/devops/e2e-data-platform
    docker-compose restart airflow-webserver

    echo "[$(date)] Webserver restarted" >> $LOGFILE
else
    echo "[$(date)] Airflow webserver OK" >> $LOGFILE
fi

# Check for worker kills in logs
KILL_COUNT=$(docker logs e2e-data-platform-airflow-webserver-1 --since 5m 2>&1 | grep -c "was sent SIGKILL")
if [ $KILL_COUNT -gt 0 ]; then
    echo "[$(date)] WARNING: $KILL_COUNT workers killed in last 5 minutes" >> $LOGFILE
    curl -s -X POST $WEBHOOK_URL -d "⚠️ Airflow: $KILL_COUNT workers killed"
fi
