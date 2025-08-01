"""
Keep Alive Service
Flask web server to maintain 24/7 uptime for the Telegram bot
"""

from flask import Flask, render_template_string
import threading
import logging
import os

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HTML template for the status page
STATUS_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spotify Audio Bot - Status</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1db954, #191414);
            color: white;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .container {
            text-align: center;
            background: rgba(255, 255, 255, 0.1);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }
        .status-icon {
            font-size: 4rem;
            margin-bottom: 20px;
        }
        h1 {
            margin: 0 0 20px 0;
            font-size: 2.5rem;
        }
        .status {
            background: #1db954;
            padding: 10px 20px;
            border-radius: 25px;
            display: inline-block;
            margin: 20px 0;
            font-weight: bold;
        }
        .features {
            text-align: left;
            margin: 30px 0;
        }
        .feature {
            margin: 10px 0;
            padding: 10px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="status-icon">🎵</div>
        <h1>Spotify Audio Bot</h1>
        <div class="status">🟢 ONLINE & READY</div>
        <div class="features">
            <div class="feature">✨ High-Quality Audio Downloads</div>
            <div class="feature">🎯 Smart Track Recognition</div>
            <div class="feature">⚡ Lightning Fast Processing</div>
            <div class="feature">🔄 24/7 Uptime Guaranteed</div>
        </div>
        <p>Bot is running smoothly and ready to process your music requests!</p>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Status page showing bot is alive"""
    return render_template_string(STATUS_TEMPLATE)

@app.route('/health')
def health():
    """Health check endpoint"""
    return {'status': 'healthy', 'service': 'spotify-audio-bot'}, 200

@app.route('/ping')
@app.route('/health')
@app.route('/')
def ping():
    """Health check endpoint"""
    return 'pong', 200, {'Content-Type': 'text/plain'}

def run_server():
    """Run the Flask server"""
    try:
        # Use port 8080 as it's commonly exposed by Replit
        port = 8080
        logger.info(f"Starting Flask server on port {port}")
        # Add more robust server settings
        app.run(
            host='0.0.0.0', 
            port=port, 
            debug=False, 
            use_reloader=False, 
            threaded=True,
            request_handler=None
        )
    except Exception as e:
        logger.error(f"Keep-alive server error: {e}")
        # Retry mechanism
        import time
        time.sleep(5)
        logger.info("Retrying server startup...")
        try:
            app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False, threaded=True)
        except Exception as retry_error:
            logger.error(f"Server retry failed: {retry_error}")

def keep_alive():
    """Start the keep-alive server in a separate thread"""
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    logger.info("🌐 Keep-alive server started on port 8080")
    return server_thread
