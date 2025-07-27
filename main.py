"""
Main entry point for the Movie Interaction Graph application.

This file serves as the entry point to run the application.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import main

if __name__ == "__main__":
    main() 