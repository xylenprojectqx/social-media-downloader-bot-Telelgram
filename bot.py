"""
Social Media Downloader Bot
==============================
Send a link → get video/audio downloaded instantly.
Supports: YouTube, TikTok, Instagram, Twitter/X, Facebook.
"""

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

from config import (
    TELEGRAM_BOT_TOKEN, ADMIN_USER_ID,
    ENABLE_YOUTUBE, ENABLE_TIKTOK, ENABLE_INSTAGRAM,
    ENABLE_TWITTER, ENABLE_FACEBOOK,
    MAX_DOWNLOADS_PER_MINUTE, MAX_DOWNLOADS_PER_DAY,
)
from downloader import (
    download_video, download_audio, detect_platform,
    is_valid_url, cleanup_user_files, format_duration,
    format_filesize,
)

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# === RATE LIMITER (simple) ===
import time
from collections import defaultdict

user_minute_counts = defaultdict(list)
user_daily_counts = defaultdict(int)
daily_reset_time = time.time()


def check_rate_limit(user_id):
    """Check if user can download."""
    global daily_reset_time
    uid = str(user_id)
    now = time.time()
    
    # Reset daily
    if now - daily_reset_time > 86400:
        user_daily_counts.clear()
        daily_reset_time = now
    
    # Clean minute
    user_minute_counts[uid] = [t for t in user_minute_counts[uid] if now - t < 60]
    
    if MAX_DOWNLOADS_PER_MINUTE > 0 and len(user_minute_counts[uid]) >= MAX_DOWNLOADS_PER_MINUTE:
        return False, "⚠️ Too many requests. Please wait 1 minute."
    
    if MAX_DOWNLOADS_PER_DAY > 0 and user_daily_counts[uid] >= MAX_DOWNLOADS_PER_DAY:
        return False, "⚠️ Daily download limit reached. Try again tomorrow."
    
    return True, None


def record_download(user_id):
    """Record a download for rate limiting."""
    uid = str(user_id)
    user_minute_counts[uid].append(time.time())
    user_daily_counts[uid] += 1


# === USER STATS ===
import json

STATS_FILE = "stats.json"

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r") as f:
            return json.load(f)
    return {"total_downloads": 0, "users": []}

def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f)

def record_user(user_id):
    stats = load_stats()
    uid = str(user_id)
    if uid not in stats["users"]:
        stats["users"].append(uid)
    stats["total_downloads"] += 1
    save_stats(stats)


# === PLATFORM EMOJIS ===
PLATFORM_EMOJI = {
    "youtube": "🔴 YouTube",
    "tiktok": "🎵 TikTok",
    "instagram": "📸 Instagram",
    "twitter": "🐦 Twitter/X",
    "facebook": "📘 Facebook",
    "unknown": "🌐 Unknown",
}


# === HANDLERS ===

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    text = (
        "👋 <b>Welcome to Media Downloader Bot!</b>\n\n"
        "Send me a link from any of these platforms:\n\n"
        "🔴 YouTube (videos & shorts)\n"
        "🎵 TikTok\n"
        "📸 Instagram (reels & posts)\n"
        "🐦 Twitter/X\n"
        "📘 Facebook\n\n"
        "I'll download it for you instantly! 🚀\n\n"
        "<b>Commands:</b>\n"
        "/start - This message\n"
        "/help - How to use\n"
        "/stats - Bot statistics\n\n"
        "Just paste a link below 👇"
    )
    
    await update.message.reply_text(text, parse_mode="HTML")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    text = (
        "📖 <b>How to use:</b>\n\n"
        "1️⃣ Copy a video link from any supported platform\n"
        "2️⃣ Paste it here\n"
        "3️⃣ Choose: 🎬 Video or 🎵 Audio\n"
        "4️⃣ Wait for download\n\n"
        "📌 <b>Supported links:</b>\n"
        "• YouTube: youtube.com, youtu.be\n"
        "• TikTok: tiktok.com, vm.tiktok.com\n"
        "• Instagram: instagram.com/reel/...\n"
        "• Twitter: twitter.com, x.com\n"
        "• Facebook: facebook.com, fb.watch\n\n"
        "⚠️ <b>Limits:</b>\n"
        f"• Max file size: 50MB\n"
        f"• {MAX_DOWNLOADS_PER_MINUTE} downloads/minute\n"
        f"• {MAX_DOWNLOADS_PER_DAY} downloads/day\n\n"
        "💡 <b>Tips:</b>\n"
        "• Private content cannot be downloaded\n"
        "• Audio download works best with YouTube\n"
        "• Short videos download faster"
    )
    
    await update.message.reply_text(text, parse_mode="HTML")


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command."""
    stats = load_stats()
    
    text = (
        f"📊 <b>Bot Statistics</b>\n\n"
        f"👥 Total users: {len(stats['users'])}\n"
        f"📥 Total downloads: {stats['total_downloads']}\n"
    )
    
    await update.message.reply_text(text, parse_mode="HTML")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages - detect URLs and offer download."""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Extract URL
    url = is_valid_url(text)
    if not url:
        await update.message.reply_text(
            "🔗 Please send a valid video link.\n\n"
            "Supported: YouTube, TikTok, Instagram, Twitter, Facebook"
        )
        return
    
    # Detect platform
    platform = detect_platform(url)
    
    if platform is None:
        await update.message.reply_text(
            "❌ Unsupported platform.\n\n"
            "Supported: YouTube, TikTok, Instagram, Twitter/X, Facebook"
        )
        return
    
    # Check if platform is enabled
    platform_enabled = {
        "youtube": ENABLE_YOUTUBE,
        "tiktok": ENABLE_TIKTOK,
        "instagram": ENABLE_INSTAGRAM,
        "twitter": ENABLE_TWITTER,
        "facebook": ENABLE_FACEBOOK,
    }
    
    if not platform_enabled.get(platform, False):
        await update.message.reply_text(f"❌ {platform.title()} downloads are disabled.")
        return
    
    # Rate limit
    allowed, reason = check_rate_limit(user_id)
    if not allowed:
        await update.message.reply_text(reason)
        return
    
    # Store URL in context for callback
    context.user_data["url"] = url
    context.user_data["platform"] = platform
    
    # Show download options
    platform_name = PLATFORM_EMOJI.get(platform, platform)
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎬 Video (MP4)", callback_data="dl_video"),
            InlineKeyboardButton("🎵 Audio (MP3)", callback_data="dl_audio"),
        ],
        [InlineKeyboardButton("❌ Cancel", callback_data="dl_cancel")],
    ])
    
    await update.message.reply_text(
        f"🔗 <b>Link detected!</b>\n\n"
        f"Platform: {platform_name}\n\n"
        f"Choose download format:",
        parse_mode="HTML",
        reply_markup=keyboard,
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle download button presses."""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    if data == "dl_cancel":
        await query.edit_message_text("❌ Download cancelled.")
        return
    
    url = context.user_data.get("url")
    if not url:
        await query.edit_message_text("⚠️ Session expired. Please send the link again.")
        return
    
    # Rate limit
    allowed, reason = check_rate_limit(user_id)
    if not allowed:
        await query.edit_message_text(reason)
        return
    
    record_download(user_id)
    record_user(user_id)
    
    platform = context.user_data.get("platform", "unknown")
    platform_name = PLATFORM_EMOJI.get(platform, platform)
    
    if data == "dl_video":
        await query.edit_message_text(
            f"⏳ <b>Downloading video...</b>\n\n"
            f"Platform: {platform_name}\n"
            f"Please wait...",
            parse_mode="HTML"
        )
        
        # Download video
        result = download_video(url, user_id)
        
        if result["success"]:
            file_path = result["file_path"]
            title = result["title"]
            duration = format_duration(result.get("duration"))
            filesize = format_filesize(result.get("filesize", 0))
            
            caption = (
                f"🎬 <b>{title}</b>\n\n"
                f"⏱️ Duration: {duration}\n"
                f"📦 Size: {filesize}\n"
                f"🌐 Platform: {platform_name}"
            )
            
            try:
                with open(file_path, "rb") as video_file:
                    await query.message.reply_video(
                        video=video_file,
                        caption=caption,
                        parse_mode="HTML",
                        supports_streaming=True,
                    )
                
                await query.edit_message_text("✅ Download complete!")
            
            except Exception as e:
                logger.error(f"Send error: {e}")
                # Try as document if video send fails
                try:
                    with open(file_path, "rb") as doc_file:
                        await query.message.reply_document(
                            document=doc_file,
                            caption=caption,
                            parse_mode="HTML",
                        )
                    await query.edit_message_text("✅ Download complete! (sent as file)")
                except:
                    await query.edit_message_text("❌ Failed to send file. It may be too large.")
            
            finally:
                cleanup_user_files(user_id)
        
        else:
            await query.edit_message_text(f"❌ {result['error']}")
    
    elif data == "dl_audio":
        await query.edit_message_text(
            f"⏳ <b>Extracting audio...</b>\n\n"
            f"Platform: {platform_name}\n"
            f"Converting to MP3...",
            parse_mode="HTML"
        )
        
        # Download audio
        result = download_audio(url, user_id)
        
        if result["success"]:
            file_path = result["file_path"]
            title = result["title"]
            duration = format_duration(result.get("duration"))
            filesize = format_filesize(result.get("filesize", 0))
            
            caption = (
                f"🎵 <b>{title}</b>\n\n"
                f"⏱️ Duration: {duration}\n"
                f"📦 Size: {filesize}\n"
                f"🌐 Platform: {platform_name}"
            )
            
            try:
                with open(file_path, "rb") as audio_file:
                    await query.message.reply_audio(
                        audio=audio_file,
                        caption=caption,
                        parse_mode="HTML",
                        title=title,
                    )
                
                await query.edit_message_text("✅ Audio extracted!")
            
            except Exception as e:
                logger.error(f"Audio send error: {e}")
                await query.edit_message_text("❌ Failed to send audio.")
            
            finally:
                cleanup_user_files(user_id)
        
        else:
            await query.edit_message_text(f"❌ {result['error']}")


# === ADMIN ===

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin stats."""
    if update.effective_user.id != ADMIN_USER_ID:
        return
    
    stats = load_stats()
    text = (
        f"🔧 <b>Admin Panel</b>\n\n"
        f"👥 Users: {len(stats['users'])}\n"
        f"📥 Downloads: {stats['total_downloads']}\n"
        f"📂 Files in temp: {len(os.listdir('downloads')) if os.path.exists('downloads') else 0}\n"
    )
    
    await update.message.reply_text(text, parse_mode="HTML")


# === MAIN ===

def main():
    """Start the bot."""
    print("""
    ╔══════════════════════════════════════════╗
    ║                                          ║
    ║   📥 Social Media Downloader Bot         ║
    ║   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   ║
    ║                                          ║
    ║   🔴 YouTube    🎵 TikTok               ║
    ║   📸 Instagram  🐦 Twitter/X            ║
    ║   📘 Facebook                            ║
    ║                                          ║
    ╚══════════════════════════════════════════╝
    """)
    
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Commands
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("admin", admin_command))
    
    # Callbacks
    app.add_handler(CallbackQueryHandler(button_callback))
    
    # Messages (URL detection)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("[✅] Bot is running! Press Ctrl+C to stop.\n")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
