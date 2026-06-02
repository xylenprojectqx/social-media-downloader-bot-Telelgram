# 📥 Social Media Downloader Telegram Bot

A Telegram bot that downloads videos and audio from YouTube, TikTok, Instagram, Twitter/X, and Facebook. Just send a link and get your media instantly.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?logo=telegram)
![yt-dlp](https://img.shields.io/badge/yt--dlp-Powered-red)
![License](https://img.shields.io/badge/License-MIT-green)

## 📸 Screenshots

<p align="center">
  <img src="images/start.png" width="350" alt="Start Menu">
  <img src="images/link detected.png" width="350" alt="Link Detected">
</p>
<p align="center">
  <img src="images/help.png" width="350" alt="Help Command">
  <img src="images/stats.png" width="350" alt="Stats">
</p>

## 🌐 Supported Platforms

| Platform | Videos | Audio | Shorts/Reels |
|----------|--------|-------|--------------|
| 🔴 YouTube | ✅ | ✅ | ✅ |
| 🎵 TikTok | ✅ | ✅ | ✅ |
| 📸 Instagram | ✅ | ✅ | ✅ Reels |
| 🐦 Twitter/X | ✅ | ✅ | ✅ |
| 📘 Facebook | ✅ | ✅ | ✅ |

## ✨ Features

- 📥 **Video Download** — MP4 format, up to 720p
- 🎵 **Audio Extract** — MP3 format, 192kbps
- ⚡ **Fast** — Powered by yt-dlp (best downloader engine)
- 🔒 **Rate Limiting** — Built-in spam protection
- 📊 **Stats** — Track total downloads and users
- 🔧 **Configurable** — Quality, limits, platforms on/off
- 🪶 **Lightweight** — Only 2 dependencies

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- FFmpeg (optional, for audio/MP3 conversion)

### Installation

```bash
git clone https://github.com/yourusername/social-media-downloader-bot.git
cd social-media-downloader-bot
```

**Windows (one click):**
```
Double-click BUILD.bat
```

**Manual:**
```bash
pip install -r requirements.txt
```

### Configuration

Edit `config.py`:

```python
TELEGRAM_BOT_TOKEN = "your-bot-token-from-botfather"
```

### Run

**Windows:**
```
Double-click START.bat
```

**Manual:**
```bash
python bot.py
```

## 📖 How to Use

1. Send any video link to the bot
2. Bot detects the platform automatically
3. Choose: 🎬 **Video (MP4)** or 🎵 **Audio (MP3)**
4. Wait a few seconds — done!

### Supported URL formats:
```
https://www.youtube.com/watch?v=...
https://youtu.be/...
https://www.youtube.com/shorts/...
https://www.tiktok.com/@user/video/...
https://vm.tiktok.com/...
https://www.instagram.com/reel/...
https://www.instagram.com/p/...
https://twitter.com/user/status/...
https://x.com/user/status/...
https://www.facebook.com/watch/...
https://fb.watch/...
```

## 📖 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/help` | How to use + supported platforms |
| `/stats` | Bot statistics |
| `/admin` | Admin panel (admin only) |

## 📁 Project Structure

```
social-media-downloader-bot/
├── bot.py              # Main bot (handlers, commands)
├── config.py           # Configuration (token, limits)
├── downloader.py       # Download engine (yt-dlp wrapper)
├── requirements.txt    # Dependencies
├── BUILD.bat           # One-click installer (Windows)
├── START.bat           # One-click launcher (Windows)
├── downloads/          # Temp files (auto-cleaned)
└── images/             # Screenshots
```

## ⚙️ Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `VIDEO_QUALITY` | 720 | Max video quality (best/720/480/360) |
| `MAX_FILE_SIZE_MB` | 50 | Maximum file size (Telegram limit) |
| `MAX_DOWNLOADS_PER_MINUTE` | 3 | Rate limit |
| `MAX_DOWNLOADS_PER_DAY` | 50 | Daily limit (0=unlimited) |
| `ENABLE_YOUTUBE` | True | Enable/disable platforms |
| `ENABLE_TIKTOK` | True | |
| `ENABLE_INSTAGRAM` | True | |
| `ENABLE_TWITTER` | True | |
| `ENABLE_FACEBOOK` | True | |

## 🎵 FFmpeg Setup (for Audio/MP3)

Audio extraction requires FFmpeg:

**Windows:**
1. Download from [ffmpeg.org](https://ffmpeg.org/download.html) or [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to PATH

**Linux:**
```bash
sudo apt install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

> Video downloads work without FFmpeg. Only MP3 conversion needs it.

## 🔧 How It Works

1. User sends a URL
2. Bot detects platform using regex patterns
3. User selects Video or Audio
4. `yt-dlp` downloads the media
5. Bot sends file via Telegram
6. Temp files are auto-cleaned

## ⚠️ Disclaimer

This bot is for **personal use only**. Respect copyright laws and platform terms of service. Don't use to redistribute copyrighted content. The developers are not responsible for misuse.

## 📄 License

MIT License — free to use, modify, and distribute.

## ⭐ Star This Repo

If you find this useful, give it a ⭐!
