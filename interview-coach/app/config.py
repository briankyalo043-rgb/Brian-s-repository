"""Settings come from environment variables. With none set, the app runs in local mode."""
import os

HOST = os.getenv("APP_HOST", "").strip().lower()  # e.g. coach.example.com
HOSTED = bool(HOST)  # hosted mode needs a login and expects HTTPS in front
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "30"))
SESSION_HOURS = 12
MAX_UPLOAD = 15 * 1024 * 1024
MAX_AUDIO_SECONDS = 300
