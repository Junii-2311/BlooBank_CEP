"""
Blood Bank Management System
Main Entry Point
Run this file to start the Flask server
"""

from app import create_app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    # Run in debug mode for development
    # Set debug=False for production
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True
    )
