"""
Configuration settings for the Spotify Audio Bot
"""

import os

# Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN', 'your_bot_token_here')

# Spotify API Configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID', 'your_spotify_client_id')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET', 'your_spotify_client_secret')

# Audio Quality Options
AUDIO_QUALITIES = {
    'high': {'format': 'bestaudio[ext=m4a]/best[ext=m4a]/bestaudio/best', 'bitrate': '320k'},
    'medium': {'format': 'bestaudio[ext=m4a]/best[ext=m4a]/bestaudio/best', 'bitrate': '192k'},
    'low': {'format': 'bestaudio[ext=m4a]/best[ext=m4a]/bestaudio/best', 'bitrate': '128k'}
}

# Demo Songs - Popular tracks for demonstration
DEMO_SONGS = [
    "https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh",  # Never Gonna Give You Up
    "https://open.spotify.com/track/1mea3bSkSGXuIRvnydlB5b",  # Bohemian Rhapsody
    "https://open.spotify.com/track/2WfaOiMkCvy7F5fcp2zZ8L",  # Don't Stop Believin'
    "https://open.spotify.com/track/0VjIjW4GlUla5Q2yqgMiTT",  # Billie Jean
    "https://open.spotify.com/track/7qiZfU4dY1lWllzX7mPBI3",  # Shape of You
    "https://open.spotify.com/track/7GhIk7Il098yCjg4BQjzvb",  # Blinding Lights
    "https://open.spotify.com/track/4uLU6hMCjMI75M1A2tKUQC",  # Watermelon Sugar
    "https://open.spotify.com/track/11dFghVXANMlKmJXsNCbNl",  # Someone Like You
]

# Bot Messages
MESSAGES = {
    'welcome': """
🎵 *Welcome to Spotify Audio Bot!* 🎵

✨ *Your Premium Music Experience Awaits* ✨

🚀 *What I can do for you:*
• 🎶 Download high-quality audio from Spotify links
• 🎯 Smart quality selection (High/Medium/Low)
• ⚡ Lightning-fast processing
• 🔄 24/7 availability

📱 *How to use:*
Simply send me any Spotify track link and I'll handle the rest!

🎧 *Ready to get started?*
    """,
    
    'help': """
🆘 *Need Help?* 🆘

📋 *Available Commands:*
• `/start` - Welcome message & bot info
• `/help` - Show this help message
• `/demo` - Try demo songs

🎵 *How to download music:*
1️⃣ Copy any Spotify track link
2️⃣ Send it to me
3️⃣ Choose your preferred quality
4️⃣ Download your audio file!

🎯 *Supported formats:*
• Spotify track links
• High-quality audio output
• Multiple quality options

💡 *Pro tip:* Use the demo feature to test the bot with popular songs!
    """,
    
    'processing': "🎵 *Processing your request...* \n⏳ Finding the perfect audio quality for you!",
    'quality_selection': "🎯 *Choose your preferred audio quality:*",
    'download_ready': "✅ *Your audio is ready!* \n🎧 Enjoy your high-quality music!",
    'error': "❌ *Oops! Something went wrong.* \n🔄 Please try again or contact support.",
    'invalid_url': "🚫 *Invalid Spotify link detected.* \n📝 Please send a valid Spotify track URL.",
    'demo_info': "🎭 *Try Demo Feature* \n🎵 Test the bot with popular songs!"
}

# Rate limiting settings
MAX_DOWNLOADS_PER_USER = 10  # Per hour
RATE_LIMIT_WINDOW = 3600  # 1 hour in seconds
