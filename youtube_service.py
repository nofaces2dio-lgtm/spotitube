"""
YouTube Service
Handles YouTube search and audio extraction using yt-dlp
"""

import yt_dlp
import os
import logging
import asyncio
import tempfile
from config import AUDIO_QUALITIES

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        """Initialize YouTube service"""
        self.temp_dir = tempfile.mkdtemp()
        logger.info(f"YouTube service initialized with temp dir: {self.temp_dir}")
    
    async def download_audio(self, search_query: str, quality: str = 'high') -> str:
        """
        Download audio from YouTube based on search query
        
        Args:
            search_query (str): Search query for YouTube
            quality (str): Audio quality (high, medium, low)
            
        Returns:
            str: Path to downloaded audio file or None if failed
        """
        try:
            # Get quality settings
            quality_config = AUDIO_QUALITIES.get(quality, AUDIO_QUALITIES['high'])
            
            # Configure yt-dlp options
            ydl_opts = {
                'format': quality_config['format'],
                'outtmpl': os.path.join(self.temp_dir, '%(title)s.%(ext)s'),
                'extractaudio': True,
                'audioformat': 'm4a',
                'audioquality': quality_config['bitrate'],
                'noplaylist': True,
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
                'writethumbnail': False,
                'writeinfojson': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
                'ignoreerrors': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'm4a',
                    'preferredquality': quality_config['bitrate'].replace('k', ''),
                }],
                'postprocessor_args': [
                    '-avoid_negative_ts', 'make_zero'
                ]
            }
            
            # Search and download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info(f"Searching YouTube for: {search_query}")
                
                # Search for the video
                search_results = ydl.extract_info(
                    f"ytsearch1:{search_query}",
                    download=False
                )
                
                if not search_results or 'entries' not in search_results or not search_results['entries']:
                    logger.error(f"No search results found for: {search_query}")
                    return None
                
                video_info = search_results['entries'][0]
                video_url = video_info['webpage_url']
                
                logger.info(f"Found video: {video_info.get('title', 'Unknown')} - {video_url}")
                
                # Download the audio
                download_info = ydl.extract_info(video_url, download=True)
                
                if download_info:
                    # Find the downloaded file
                    video_title = download_info.get('title', 'audio')
                    
                    # Clean the title for filename
                    safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                    
                    # Look for the downloaded file
                    for file in os.listdir(self.temp_dir):
                        if file.endswith(('.m4a', '.mp3', '.webm', '.ogg')):
                            file_path = os.path.join(self.temp_dir, file)
                            logger.info(f"Audio downloaded successfully: {file_path}")
                            return file_path
                    
                    logger.error("Downloaded file not found in temp directory")
                    return None
                else:
                    logger.error("Download failed - no download info returned")
                    return None
                    
        except Exception as e:
            logger.error(f"Error downloading audio for '{search_query}': {e}")
            return None
    
    async def get_video_info(self, search_query: str) -> dict:
        """
        Get video information without downloading
        
        Args:
            search_query (str): Search query for YouTube
            
        Returns:
            dict: Video information
        """
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                search_results = ydl.extract_info(
                    f"ytsearch1:{search_query}",
                    download=False
                )
                
                if search_results and 'entries' in search_results and search_results['entries']:
                    video_info = search_results['entries'][0]
                    return {
                        'title': video_info.get('title', ''),
                        'duration': video_info.get('duration', 0),
                        'uploader': video_info.get('uploader', ''),
                        'view_count': video_info.get('view_count', 0),
                        'upload_date': video_info.get('upload_date', ''),
                        'url': video_info.get('webpage_url', '')
                    }
                else:
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting video info for '{search_query}': {e}")
            return None
    
    def cleanup_file(self, file_path: str):
        """
        Clean up downloaded file
        
        Args:
            file_path (str): Path to file to delete
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {e}")
    
    def cleanup_temp_dir(self):
        """Clean up temporary directory"""
        try:
            import shutil
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                logger.info(f"Cleaned up temp directory: {self.temp_dir}")
        except Exception as e:
            logger.error(f"Error cleaning up temp directory: {e}")
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.cleanup_temp_dir()
