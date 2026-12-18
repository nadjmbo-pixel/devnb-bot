"""Web server for Render deployment.

Runs the Telegram bot in the MAIN thread (python-telegram-bot needs this for
signal handlers) and a tiny HTTP health server in a background thread, so
Render sees the service as healthy. A keep-alive workflow pings /health every
10 minutes to stop the free instance from sleeping.
"""

from __future__ import annotations

import logging
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from bot.app import build_application
from bot.config import ConfigError, get_settings
from bot.utils.logger import setup_logging

logger = logging.getLogger("bot.web")


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *_args: object) -> None:
        pass  # keep logs clean


def serve_health(port: int) -> None:
    ThreadingHTTPServer(("0.0.0.0", port), HealthHandler).serve_forever()


def main() -> None:
    port = int(os.getenv("PORT", "10000"))
    threading.Thread(
        target=serve_health, args=(port,), name="health-server", daemon=True
    ).start()
    logger.info("Health server listening on 0.0.0.0:%s", port)

    try:
        settings = get_settings()
    except ConfigError as exc:
        logger.error("Configuration error: %s", exc)
        return
    settings.ensure_dirs()
    setup_logging(settings.log_file, settings.log_level)
    app = build_application(settings)
    logger.info("Starting polling (Render worker)...")
    # run_polling must run in the main thread (PTB installs signal handlers).
    app.run_polling(
        allowed_updates=None,
        timeout=30,
        poll_interval=1.0,
        drop_pending_updates=False,
        close_loop=True,
    )


if __name__ == "__main__":
    main()
