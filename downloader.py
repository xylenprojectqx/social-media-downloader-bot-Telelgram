"""
Media Downloader Engine
========================
Downloads videos/audio from multiple platforms using yt-dlp.
Supports: YouTube, TikTok, Instagram, Twitter/X, Facebook.
"""

import os
import re
import yt_dlp
from config import DOWNLOAD_DIR, MAX_FILE_SIZE_MB, VIDEO_QUALITY


# Ensure download directory exists
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


# === PLATFORM DETECTION ===

PLATFORM_PATTERNS = {
    "youtube": [
        r"(youtube\.com|youtu\.be)",
    ],
    "tiktok": [
        r"(tiktok\.com|vm\.tiktok\.com)",
    ],
    "instagram": [
        r"(instagram\.com|instagr\.am)",
    ],
    "twitter": [
        r"(twitter\.com|x\.com)",
    ],
    "facebook": [
        r"(facebook\.com|fb\.watch)",
    ],
}


def detect_platform(url):
    """Detect which platform a URL belongs to."""
    for platform, patterns in PLATFORM_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return platform
    return None


def is_valid_url(text):
    """Check if text contains a valid URL."""
    url_pattern = r'https?://[^\s<>\"\']+|www\.[^\s<>\"\']+'
    match = re.search(url_pattern, text)
    return match.group(0) if match else None


# === DOWNLOAD FUNCTIONS ===

def download_video(url, user_id):
    """
    Download video from URL.
    
    Returns:
        dict with keys: success, file_path, title, duration, filesize, platform, error
    """
    platform = detect_platform(url)
    
    # Quality mapping
    quality_map = {
        "best": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "720": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best",
        "480": "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best",
        "360": "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best",
    }
    
    format_str = quality_map.get(VIDEO_QUALITY, quality_map["720"])
    
    output_template = os.path.join(DOWNLOAD_DIR, f"{user_id}_%(id)s.%(ext)s")
    
    ydl_opts = {
        "format": format_str,
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "merge_output_format": "mp4",
        "socket_timeout": 30,
        "retries": 3,
        # Size limit
        "max_filesize": MAX_FILE_SIZE_MB * 1024 * 1024,
    }
    
    # Platform-specific options
    if platform == "tiktok":
        ydl_opts["format"] = "best[ext=mp4]/best"
    elif platform == "instagram":
        ydl_opts["format"] = "best[ext=mp4]/best"
    elif platform == "twitter":
        ydl_opts["format"] = "best[ext=mp4]/best"
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Get info first
            info = ydl.extract_info(url, download=False)
            
            if info is None:
                return {"success": False, "error": "Could not extract video info."}
            
            title = info.get("title", "Unknown")
            duration = info.get("duration", 0)
            
            # Check estimated filesize
            filesize = info.get("filesize") or info.get("filesize_approx") or 0
            if filesize > MAX_FILE_SIZE_MB * 1024 * 1024:
                return {
                    "success": False,
                    "error": f"File too large ({filesize // (1024*1024)}MB). Max: {MAX_FILE_SIZE_MB}MB."
                }
            
            # Download
            ydl.download([url])
            
            # Find downloaded file
            file_path = None
            for f in os.listdir(DOWNLOAD_DIR):
                if f.startswith(f"{user_id}_") and not f.endswith(".part"):
                    file_path = os.path.join(DOWNLOAD_DIR, f)
                    break
            
            if file_path and os.path.exists(file_path):
                actual_size = os.path.getsize(file_path)
                
                # Check actual size
                if actual_size > MAX_FILE_SIZE_MB * 1024 * 1024:
                    os.remove(file_path)
                    return {
                        "success": False,
                        "error": f"File too large ({actual_size // (1024*1024)}MB). Max: {MAX_FILE_SIZE_MB}MB."
                    }
                
                return {
                    "success": True,
                    "file_path": file_path,
                    "title": title[:100],
                    "duration": duration,
                    "filesize": actual_size,
                    "platform": platform or "unknown",
                }
            else:
                return {"success": False, "error": "Download completed but file not found."}
    
    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e)[:200]
        if "Private" in error_msg or "private" in error_msg:
            return {"success": False, "error": "This content is private."}
        elif "unavailable" in error_msg.lower():
            return {"success": False, "error": "Content is unavailable or deleted."}
        elif "age" in error_msg.lower():
            return {"success": False, "error": "Age-restricted content. Cannot download."}
        return {"success": False, "error": f"Download failed: {error_msg}"}
    
    except Exception as e:
        return {"success": False, "error": f"Error: {str(e)[:200]}"}


def download_audio(url, user_id):
    """
    Download audio only (MP3) from URL.
    
    Returns:
        dict with keys: success, file_path, title, duration, filesize, error
    """
    output_template = os.path.join(DOWNLOAD_DIR, f"{user_id}_audio_%(id)s.%(ext)s")
    
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 3,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if info is None:
                return {"success": False, "error": "Could not extract audio info."}
            
            title = info.get("title", "Unknown")
            duration = info.get("duration", 0)
            
            # Download
            ydl.download([url])
            
            # Find downloaded MP3 file
            file_path = None
            for f in os.listdir(DOWNLOAD_DIR):
                if f.startswith(f"{user_id}_audio_") and f.endswith(".mp3"):
                    file_path = os.path.join(DOWNLOAD_DIR, f)
                    break
            
            if file_path and os.path.exists(file_path):
                actual_size = os.path.getsize(file_path)
                
                if actual_size > MAX_FILE_SIZE_MB * 1024 * 1024:
                    os.remove(file_path)
                    return {"success": False, "error": f"Audio too large. Max: {MAX_FILE_SIZE_MB}MB."}
                
                return {
                    "success": True,
                    "file_path": file_path,
                    "title": title[:100],
                    "duration": duration,
                    "filesize": actual_size,
                    "platform": detect_platform(url) or "unknown",
                }
            else:
                return {"success": False, "error": "Audio extraction failed."}
    
    except Exception as e:
        return {"success": False, "error": f"Error: {str(e)[:200]}"}


def get_video_info(url):
    """
    Get video info without downloading.
    
    Returns:
        dict with title, duration, thumbnail, platform
    """
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 15,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if info:
                return {
                    "success": True,
                    "title": info.get("title", "Unknown"),
                    "duration": info.get("duration", 0),
                    "thumbnail": info.get("thumbnail"),
                    "platform": detect_platform(url) or "unknown",
                    "uploader": info.get("uploader", "Unknown"),
                }
    except:
        pass
    
    return {"success": False}


def cleanup_user_files(user_id):
    """Remove all downloaded files for a user."""
    if not os.path.exists(DOWNLOAD_DIR):
        return
    
    for f in os.listdir(DOWNLOAD_DIR):
        if f.startswith(f"{user_id}_"):
            try:
                os.remove(os.path.join(DOWNLOAD_DIR, f))
            except:
                pass


def format_duration(seconds):
    """Format seconds to HH:MM:SS or MM:SS."""
    if not seconds:
        return "Unknown"
    
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_filesize(bytes_size):
    """Format bytes to human readable."""
    if bytes_size < 1024:
        return f"{bytes_size} B"
    elif bytes_size < 1024 * 1024:
        return f"{bytes_size / 1024:.1f} KB"
    else:
        return f"{bytes_size / (1024 * 1024):.1f} MB"
