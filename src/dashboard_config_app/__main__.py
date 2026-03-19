from __future__ import annotations

from . import create_app

app = create_app()

if __name__ == "__main__":  # pragma: no cover - entrypoint CLI
    # Chạy development server đơn giản.
    # Trong thực tế có thể dùng gunicorn, uwsgi, hoặc reverse proxy (nginx) phía trước.
    app.run(host="0.0.0.0", port=5000, debug=True)


