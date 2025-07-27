"""
Main Flask application for the Movie Interaction Graph.

This is the entry point for the web application that provides:
- Script parsing from IMSDb URLs
- XML generation and download
- Character interaction visualization
- Neo4j graph database integration
"""

from flask import Flask
from config import FLASK_DEBUG, FLASK_HOST, FLASK_PORT
from database import db
from routes import register_routes


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Register all routes
    register_routes(app)
    
    return app


def main():
    """Main entry point for the application."""
    app = create_app()
    
    try:
        print("Starting Movie Interaction Graph application...")
        print(f"Server will be available at: http://{FLASK_HOST}:{FLASK_PORT}")
        print("Press Ctrl+C to stop the server")
        
        app.run(
            debug=FLASK_DEBUG,
            host=FLASK_HOST,
            port=FLASK_PORT
        )
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Error starting server: {e}")
    finally:
        # Clean up database connection
        db.close()


if __name__ == "__main__":
    main() 