"""
Configuration settings for the Movie Interaction Graph application.

This module contains all configuration constants, database settings,
and application-wide parameters.
"""

# Neo4j Database Configuration
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "forrest123"

# Flask Application Configuration
FLASK_DEBUG = True
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000

# Script Parsing Configuration
MAX_SCENES_DEFAULT = 15
USER_AGENT = "Mozilla/5.0"

# File Configuration
XML_DOWNLOAD_FILENAME = "script_dialogue.xml"
XML_MIMETYPE = "application/xml"

# Graph Visualization Configuration
GRAPH_LAYOUT = "grid"
GRAPH_ROWS = 3
GRAPH_PADDING = 20
GRAPH_HEIGHT = "520px"

# Character Interaction Analysis
INTERACTION_RELATIONSHIP_TYPE = "INTERACTS"
CHARACTER_LABEL = "Character" 