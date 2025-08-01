"""
Telegram Bot Handlers
Contains all command and message handlers for the Spotify Audio Bot
"""

import logging
import random
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from spotify_service import SpotifyService
from youtube_service import YouTubeService
from config import MESSAGES, DEMO_SONGS
from utils import is_valid_spotify_url, extract_track_id, format_file_size

logger = logging.getLogger(__name__)

# Initialize services
spotify_service = SpotifyService()
youtube_service = YouTubeService()

# User session storage
user_sessions = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    
    # Create welcome keyboard
    keyboard = [
        [
            InlineKeyboardButton("🎵 Try Demo", callback_data="demo"),
            InlineKeyboardButton("🆘 Help", callback_data="help")
        ],
        [
            InlineKeyboardButton("📱 Share Bot", 
                               url=f"https://t.me/share/url?url=https://t.me/{context.bot.username}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        MESSAGES['welcome'],
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )
    
    logger.info(f"User {user.id} started the bot")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    keyboard = [
        [
            InlineKeyboardButton("🎵 Try Demo", callback_data="demo"),
            InlineKeyboardButton("🏠 Back to Start", callback_data="start")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        MESSAGES['help'],
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

async def demo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /demo command"""
    await show_demo_options(update, context)

async def show_demo_options(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show demo song options"""
    # Select 3 random demo songs
    demo_songs = random.sample(DEMO_SONGS, 3)
    
    keyboard = []
    for i, song_url in enumerate(demo_songs, 1):
        # Get track info for better button labels
        track_id = extract_track_id(song_url)
        if track_id:
            track_info = await spotify_service.get_track_info(track_id)
            if track_info:
                button_text = f"🎵 {track_info['name'][:20]}..."
            else:
                button_text = f"🎵 Demo Song {i}"
        else:
            button_text = f"🎵 Demo Song {i}"
            
        keyboard.append([InlineKeyboardButton(
            button_text, 
            callback_data=f"demo_copy:{song_url}"
        )])
    
    keyboard.append([
        InlineKeyboardButton("🔄 More Songs", callback_data="demo"),
        InlineKeyboardButton("🏠 Main Menu", callback_data="start")
    ])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    message_text = MESSAGES['demo_info'] + "\n\n🎯 *Choose a song to copy its link:*"
    
    if update.message:
        await update.message.reply_text(
            message_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    else:
        await update.callback_query.edit_message_text(
            message_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )

async def handle_spotify_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Spotify URL messages"""
    user_id = update.effective_user.id
    message_text = update.message.text
    
    if not is_valid_spotify_url(message_text):
        keyboard = [
            [
                InlineKeyboardButton("🎵 Try Demo", callback_data="demo"),
                InlineKeyboardButton("🆘 Help", callback_data="help")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            MESSAGES['invalid_url'],
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
        return
    
    # Show processing message
    processing_msg = await update.message.reply_text(
        MESSAGES['processing'],
        parse_mode=ParseMode.MARKDOWN
    )
    
    try:
        # Extract track ID and get track info
        track_id = extract_track_id(message_text)
        if not track_id:
            raise Exception("Could not extract track ID")
        
        track_info = await spotify_service.get_track_info(track_id)
        if not track_info:
            raise Exception("Could not fetch track information")
        
        # Store track info in user session
        user_sessions[user_id] = {
            'track_info': track_info,
            'spotify_url': message_text
        }
        
        # Show quality selection
        await show_quality_selection(update, context, track_info, processing_msg)
        
    except Exception as e:
        logger.error(f"Error processing Spotify URL: {e}")
        await processing_msg.edit_text(
            MESSAGES['error'],
            parse_mode=ParseMode.MARKDOWN
        )

async def show_quality_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, 
                               track_info: dict, processing_msg):
    """Show quality selection options"""
    keyboard = [
        [
            InlineKeyboardButton("🔥 High Quality (320kbps)", callback_data="quality:high"),
        ],
        [
            InlineKeyboardButton("⚡ Medium Quality (192kbps)", callback_data="quality:medium"),
        ],
        [
            InlineKeyboardButton("📱 Low Quality (128kbps)", callback_data="quality:low"),
        ],
        [
            InlineKeyboardButton("❌ Cancel", callback_data="cancel")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    track_text = (
        f"🎵 *{track_info['name']}*\n"
        f"👤 *Artist:* {track_info['artist']}\n"
        f"💿 *Album:* {track_info['album']}\n\n"
        f"{MESSAGES['quality_selection']}"
    )
    
    await processing_msg.edit_text(
        track_text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

async def handle_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all button callbacks"""
    query = update.callback_query
    await query.answer()
    
    callback_data = query.data
    user_id = update.effective_user.id
    
    if callback_data == "start":
        await start_callback(update, context)
    elif callback_data == "help":
        await help_callback(update, context)
    elif callback_data == "demo":
        await show_demo_options(update, context)
    elif callback_data.startswith("demo_copy:"):
        await handle_demo_copy(update, context, callback_data)
    elif callback_data.startswith("quality:"):
        await handle_quality_selection(update, context, callback_data)
    elif callback_data == "cancel":
        await handle_cancel(update, context)

async def start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle start button callback"""
    keyboard = [
        [
            InlineKeyboardButton("🎵 Try Demo", callback_data="demo"),
            InlineKeyboardButton("🆘 Help", callback_data="help")
        ],
        [
            InlineKeyboardButton("📱 Share Bot", 
                               url=f"https://t.me/share/url?url=https://t.me/{context.bot.username}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        MESSAGES['welcome'],
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

async def help_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle help button callback"""
    keyboard = [
        [
            InlineKeyboardButton("🎵 Try Demo", callback_data="demo"),
            InlineKeyboardButton("🏠 Back to Start", callback_data="start")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        MESSAGES['help'],
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )

async def handle_demo_copy(update: Update, context: ContextTypes.DEFAULT_TYPE, callback_data: str):
    """Handle demo song copy"""
    song_url = callback_data.split(":", 1)[1]
    
    await update.callback_query.edit_message_text(
        f"📋 *Demo Link Copied!*\n\n`{song_url}`\n\n"
        "✨ Copy the link above and send it back to me to test the download feature!\n\n"
        "🎯 *Tip:* Tap and hold the link to copy it easily.",
        parse_mode=ParseMode.MARKDOWN
    )

async def handle_quality_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                 callback_data: str):
    """Handle quality selection"""
    user_id = update.effective_user.id
    quality = callback_data.split(":")[1]
    
    if user_id not in user_sessions:
        await update.callback_query.edit_message_text(
            "❌ Session expired. Please send the Spotify link again.",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    track_info = user_sessions[user_id]['track_info']
    
    # Update message to show download in progress
    await update.callback_query.edit_message_text(
        f"🎵 *{track_info['name']}*\n"
        f"👤 *Artist:* {track_info['artist']}\n\n"
        f"⏳ *Preparing your {quality} quality audio...*\n"
        f"🔄 This may take a few moments.",
        parse_mode=ParseMode.MARKDOWN
    )
    
    try:
        # Download audio from YouTube
        search_query = f"{track_info['artist']} - {track_info['name']}"
        audio_file = await youtube_service.download_audio(search_query, quality)
        
        if audio_file:
            # Send the audio file
            with open(audio_file, 'rb') as audio:
                file_size = format_file_size(audio_file)
                
                await context.bot.send_audio(
                    chat_id=update.effective_chat.id,
                    audio=audio,
                    title=track_info['name'],
                    performer=track_info['artist'],
                    caption=f"🎵 *{track_info['name']}*\n👤 {track_info['artist']}\n📊 Quality: {quality.title()}\n📁 Size: {file_size}",
                    parse_mode=ParseMode.MARKDOWN
                )
            
            # Clean up
            youtube_service.cleanup_file(audio_file)
            
            # Success message with options
            keyboard = [
                [
                    InlineKeyboardButton("🎵 Download Another", callback_data="start"),
                    InlineKeyboardButton("📱 Share Bot", 
                                       url=f"https://t.me/share/url?url=https://t.me/{context.bot.username}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.callback_query.edit_message_text(
                f"✅ *Download Complete!*\n\n"
                f"🎧 Enjoy your music!\n"
                f"⭐ Rate: {quality.title()} Quality",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
        else:
            raise Exception("Download failed")
            
    except Exception as e:
        logger.error(f"Error downloading audio: {e}")
        keyboard = [
            [
                InlineKeyboardButton("🔄 Try Again", callback_data="start"),
                InlineKeyboardButton("🆘 Help", callback_data="help")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.callback_query.edit_message_text(
            MESSAGES['error'],
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    # Clean up session
    if user_id in user_sessions:
        del user_sessions[user_id]

async def handle_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle cancel button"""
    user_id = update.effective_user.id
    
    # Clean up session
    if user_id in user_sessions:
        del user_sessions[user_id]
    
    keyboard = [
        [
            InlineKeyboardButton("🏠 Main Menu", callback_data="start"),
            InlineKeyboardButton("🎵 Try Demo", callback_data="demo")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        "❌ *Operation Cancelled*\n\n🎵 Ready for your next request!",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=reply_markup
    )
