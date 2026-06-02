"""
Social Media Downloader Bot - Configuration
=============================================
Supports: YouTube, TikTok, Instagram, Twitter/X, Facebook
"""

# === TELEGRAM SETTINGS ===
TELEGRAM_BOT_TOKEN = "8970455519:AAHJPb4QTuZeu8hzCaEEHr-C7qSNdvfyFTI"

# === ADMIN ===
ADMIN_USER_ID = 123456789

# === DOWNLOAD SETTINGS ===
# Maximum file size to send via Telegram (50MB limit)
MAX_FILE_SIZE_MB = 50

# Video quality preference: "best", "720", "480", "360"
VIDEO_QUALITY = "720"

# Download directory (auto-cleaned after sending)
DOWNLOAD_DIR = "downloads"

# === RATE LIMITING ===
MAX_DOWNLOADS_PER_MINUTE = 3
MAX_DOWNLOADS_PER_DAY = 50  # 0 = unlimited

# === SUPPORTED PLATFORMS ===
# Enable/disable platforms
ENABLE_YOUTUBE = True
ENABLE_TIKTOK = True
ENABLE_INSTAGRAM = True
ENABLE_TWITTER = True
ENABLE_FACEBOOK = True

# === LANGUAGE ===
DEFAULT_LANGUAGE = "en"
