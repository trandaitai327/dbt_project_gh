#!/bin/bash
# Script helper để chạy Flask Dashboard Config App

# Chuyển vào thư mục src để Python tìm được module dashboard_config_app
cd "$(dirname "$0")/src" || exit 1

# Set FLASK_APP
export FLASK_APP=dashboard_config_app:create_app

# Chạy Flask
flask run --host=0.0.0.0 --port=5000
