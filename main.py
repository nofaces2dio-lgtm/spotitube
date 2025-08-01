#!/usr/bin/env python3
"""
Spotify Audio Bot - Main Entry Point
A Telegram bot that processes Spotify URLs and delivers high-quality audio files
"""

import logging
import os
import threading
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from keep_alive import keep_alive
from bot_handlers import (
    start_command, help_command, handle_spotify_url, 
    handle_button_callback, demo_command
)
from config import BOT_TOKEN

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Main function to initialize and run the bot"""
    
    # Start the keep-alive server in a separate thread
    keep_alive()
    
    # Small delay to ensure server starts
    import time
    time.sleep(2)
    
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("demo", demo_command))
    
    # Add callback query handler for buttons
    application.add_handler(CallbackQueryHandler(handle_button_callback))
    
    # Add message handler for Spotify URLs
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        handle_spotify_url
    ))
    
    logger.info("🎵 Spotify Audio Bot is starting...")
    
    # Run the bot
    application.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == '__main__':
    main()
