"""Thin re-export so the application wires admin handlers from one place.

The implementation lives in :mod:`bot.admin.panel`.
"""

from bot.admin.panel import admin_callback, admin_command

__all__ = ["admin_callback", "admin_command"]
