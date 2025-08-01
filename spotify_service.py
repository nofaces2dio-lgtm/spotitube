"""
Spotify Service
Handles Spotify API integration for track information retrieval
"""

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import logging
from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET

logger = logging.getLogger(__name__)

class SpotifyService:
    def __init__(self):
        """Initialize Spotify service with client credentials"""
        try:
            self.spotify = spotipy.Spotify(
                client_credentials_manager=SpotifyClientCredentials(
                    client_id=SPOTIFY_CLIENT_ID,
                    client_secret=SPOTIFY_CLIENT_SECRET
                )
            )
            logger.info("Spotify service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Spotify service: {e}")
            self.spotify = None
    
    async def get_track_info(self, track_id: str) -> dict:
        """
        Get track information from Spotify
        
        Args:
            track_id (str): Spotify track ID
            
        Returns:
            dict: Track information containing name, artist, album, etc.
        """
        if not self.spotify:
            logger.error("Spotify service not initialized")
            return None
        
        try:
            # Get track information
            track = self.spotify.track(track_id)
            
            if not track:
                logger.error(f"Track not found: {track_id}")
                return None
            
            # Extract relevant information
            track_info = {
                'id': track['id'],
                'name': track['name'],
                'artist': ', '.join([artist['name'] for artist in track['artists']]),
                'album': track['album']['name'],
                'duration_ms': track['duration_ms'],
                'popularity': track['popularity'],
                'preview_url': track.get('preview_url'),
                'external_urls': track.get('external_urls', {}),
                'release_date': track['album'].get('release_date', ''),
                'explicit': track.get('explicit', False)
            }
            
            logger.info(f"Retrieved track info: {track_info['artist']} - {track_info['name']}")
            return track_info
            
        except spotipy.exceptions.SpotifyException as e:
            logger.error(f"Spotify API error for track {track_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting track info for {track_id}: {e}")
            return None
    
    async def get_album_tracks(self, album_id: str) -> list:
        """
        Get all tracks from a Spotify album
        
        Args:
            album_id (str): Spotify album ID
            
        Returns:
            list: List of track information dictionaries
        """
        if not self.spotify:
            logger.error("Spotify service not initialized")
            return []
        
        try:
            # Get album information
            album = self.spotify.album(album_id)
            tracks = []
            
            for track in album['tracks']['items']:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': album['name'],
                    'track_number': track['track_number'],
                    'duration_ms': track['duration_ms'],
                    'explicit': track.get('explicit', False)
                }
                tracks.append(track_info)
            
            logger.info(f"Retrieved {len(tracks)} tracks from album: {album['name']}")
            return tracks
            
        except spotipy.exceptions.SpotifyException as e:
            logger.error(f"Spotify API error for album {album_id}: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error getting album tracks for {album_id}: {e}")
            return []
    
    async def get_playlist_tracks(self, playlist_id: str, limit: int = 50) -> list:
        """
        Get tracks from a Spotify playlist
        
        Args:
            playlist_id (str): Spotify playlist ID
            limit (int): Maximum number of tracks to retrieve
            
        Returns:
            list: List of track information dictionaries
        """
        if not self.spotify:
            logger.error("Spotify service not initialized")
            return []
        
        try:
            # Get playlist information
            playlist = self.spotify.playlist(playlist_id)
            tracks = []
            
            # Get tracks (handle pagination)
            results = self.spotify.playlist_tracks(playlist_id, limit=limit)
            
            for item in results['items']:
                if item['track'] and item['track']['id']:  # Skip local tracks
                    track = item['track']
                    track_info = {
                        'id': track['id'],
                        'name': track['name'],
                        'artist': ', '.join([artist['name'] for artist in track['artists']]),
                        'album': track['album']['name'],
                        'duration_ms': track['duration_ms'],
                        'popularity': track.get('popularity', 0),
                        'explicit': track.get('explicit', False),
                        'added_at': item.get('added_at', '')
                    }
                    tracks.append(track_info)
            
            logger.info(f"Retrieved {len(tracks)} tracks from playlist: {playlist['name']}")
            return tracks
            
        except spotipy.exceptions.SpotifyException as e:
            logger.error(f"Spotify API error for playlist {playlist_id}: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error getting playlist tracks for {playlist_id}: {e}")
            return []
    
    async def search_tracks(self, query: str, limit: int = 10) -> list:
        """
        Search for tracks on Spotify
        
        Args:
            query (str): Search query
            limit (int): Maximum number of results
            
        Returns:
            list: List of track information dictionaries
        """
        if not self.spotify:
            logger.error("Spotify service not initialized")
            return []
        
        try:
            results = self.spotify.search(q=query, type='track', limit=limit)
            tracks = []
            
            for track in results['tracks']['items']:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'duration_ms': track['duration_ms'],
                    'popularity': track['popularity'],
                    'explicit': track.get('explicit', False),
                    'external_urls': track.get('external_urls', {})
                }
                tracks.append(track_info)
            
            logger.info(f"Found {len(tracks)} tracks for query: {query}")
            return tracks
            
        except spotipy.exceptions.SpotifyException as e:
            logger.error(f"Spotify search error for query '{query}': {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching for '{query}': {e}")
            return []
