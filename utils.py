"""
Utility functions for the Spotify Audio Bot
"""

import re
import os
import logging
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)

def is_valid_spotify_url(url: str) -> bool:
    """
    Check if the URL is a valid Spotify URL
    
    Args:
        url (str): URL to validate
        
    Returns:
        bool: True if valid Spotify URL, False otherwise
    """
    if not url:
        return False
    
    # Spotify URL patterns
    spotify_patterns = [
        r'https?://open\.spotify\.com/(track|album|playlist)/([a-zA-Z0-9]+)',
        r'https?://spotify\.link/([a-zA-Z0-9]+)',
        r'spotify:(track|album|playlist):([a-zA-Z0-9]+)'
    ]
    
    for pattern in spotify_patterns:
        if re.match(pattern, url.strip()):
            return True
    
    return False

def extract_track_id(spotify_url: str) -> str:
    """
    Extract track ID from Spotify URL
    
    Args:
        spotify_url (str): Spotify URL
        
    Returns:
        str: Track ID or None if not found
    """
    if not spotify_url:
        return None
    
    try:
        # Handle different Spotify URL formats
        url = spotify_url.strip()
        
        # Standard Spotify URLs
        if 'open.spotify.com' in url:
            # Extract track ID from open.spotify.com URLs
            match = re.search(r'open\.spotify\.com/track/([a-zA-Z0-9]+)', url)
            if match:
                return match.group(1)
        
        # Spotify URI format
        elif url.startswith('spotify:track:'):
            return url.split(':')[-1]
        
        # Short Spotify links
        elif 'spotify.link' in url:
            # These would need to be resolved, but for now return None
            logger.warning(f"Short Spotify links not supported yet: {url}")
            return None
        
        return None
        
    except Exception as e:
        logger.error(f"Error extracting track ID from {spotify_url}: {e}")
        return None

def extract_album_id(spotify_url: str) -> str:
    """
    Extract album ID from Spotify URL
    
    Args:
        spotify_url (str): Spotify URL
        
    Returns:
        str: Album ID or None if not found
    """
    if not spotify_url:
        return None
    
    try:
        url = spotify_url.strip()
        
        if 'open.spotify.com' in url:
            match = re.search(r'open\.spotify\.com/album/([a-zA-Z0-9]+)', url)
            if match:
                return match.group(1)
        
        elif url.startswith('spotify:album:'):
            return url.split(':')[-1]
        
        return None
        
    except Exception as e:
        logger.error(f"Error extracting album ID from {spotify_url}: {e}")
        return None

def extract_playlist_id(spotify_url: str) -> str:
    """
    Extract playlist ID from Spotify URL
    
    Args:
        spotify_url (str): Spotify URL
        
    Returns:
        str: Playlist ID or None if not found
    """
    if not spotify_url:
        return None
    
    try:
        url = spotify_url.strip()
        
        if 'open.spotify.com' in url:
            match = re.search(r'open\.spotify\.com/playlist/([a-zA-Z0-9]+)', url)
            if match:
                return match.group(1)
        
        elif url.startswith('spotify:playlist:'):
            return url.split(':')[-1]
        
        return None
        
    except Exception as e:
        logger.error(f"Error extracting playlist ID from {spotify_url}: {e}")
        return None

def get_spotify_url_type(spotify_url: str) -> str:
    """
    Determine the type of Spotify URL (track, album, playlist)
    
    Args:
        spotify_url (str): Spotify URL
        
    Returns:
        str: URL type ('track', 'album', 'playlist') or None
    """
    if not spotify_url:
        return None
    
    url = spotify_url.strip()
    
    if 'track' in url:
        return 'track'
    elif 'album' in url:
        return 'album'
    elif 'playlist' in url:
        return 'playlist'
    
    return None

def format_duration(duration_ms: int) -> str:
    """
    Format duration from milliseconds to MM:SS format
    
    Args:
        duration_ms (int): Duration in milliseconds
        
    Returns:
        str: Formatted duration string
    """
    if not duration_ms:
        return "0:00"
    
    try:
        total_seconds = duration_ms // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}:{seconds:02d}"
    except:
        return "0:00"

def format_file_size(file_path: str) -> str:
    """
    Get formatted file size
    
    Args:
        file_path (str): Path to file
        
    Returns:
        str: Formatted file size
    """
    try:
        if os.path.exists(file_path):
            size_bytes = os.path.getsize(file_path)
            
            # Convert to appropriate unit
            if size_bytes < 1024:
                return f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.1f} KB"
            elif size_bytes < 1024 * 1024 * 1024:
                return f"{size_bytes / (1024 * 1024):.1f} MB"
            else:
                return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
        else:
            return "Unknown"
    except Exception as e:
        logger.error(f"Error getting file size for {file_path}: {e}")
        return "Unknown"

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters
    
    Args:
        filename (str): Original filename
        
    Returns:
        str: Sanitized filename
    """
    if not filename:
        return "audio"
    
    # Remove invalid characters for filenames
    invalid_chars = r'[<>:"/\\|?*]'
    sanitized = re.sub(invalid_chars, '', filename)
    
    # Remove extra spaces and limit length
    sanitized = re.sub(r'\s+', ' ', sanitized).strip()
    if len(sanitized) > 100:
        sanitized = sanitized[:100]
    
    return sanitized or "audio"

def validate_quality(quality: str) -> str:
    """
    Validate and normalize quality setting
    
    Args:
        quality (str): Quality setting
        
    Returns:
        str: Validated quality ('high', 'medium', 'low')
    """
    if not quality:
        return 'high'
    
    quality = quality.lower().strip()
    
    if quality in ['high', 'best', '320', '320k']:
        return 'high'
    elif quality in ['medium', 'mid', '192', '192k']:
        return 'medium'
    elif quality in ['low', 'worst', '128', '128k']:
        return 'low'
    else:
        return 'high'  # Default to high quality

def escape_markdown(text: str) -> str:
    """
    Escape special characters for Telegram Markdown
    
    Args:
        text (str): Text to escape
        
    Returns:
        str: Escaped text
    """
    if not text:
        return ""
    
    # Characters that need escaping in Telegram Markdown
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    
    escaped = text
    for char in escape_chars:
        escaped = escaped.replace(char, f'\\{char}')
    
    return escaped

def truncate_text(text: str, max_length: int = 50) -> str:
    """
    Truncate text to specified length with ellipsis
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length
        
    Returns:
        str: Truncated text
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."
