# Movie Interaction Graph - Project Overview

**Team:** Ziad Elshereif, Shehabeldin Solyman, Ahmed Eid

## Overview

This project, **Movie Interaction Graph**, analyzes character interactions in movie scripts using LAF/GrAF for annotation, Neo4j for visualization, and Flask for web interface. It explores narrative structures with nodes (Characters) and relationships (Interactions), providing comprehensive character analysis and multiple export formats.

## Core Components

### Application Files
1. **main.py** - Application entry point
2. **src/app.py** - Flask application factory
3. **src/config.py** - Configuration management
4. **src/database.py** - Neo4j database operations
5. **src/script_parser.py** - Script parsing and processing
6. **src/templates.py** - HTML templates and styling
7. **src/routes.py** - Flask route handlers
8. **src/lafgraf_generator.py** - LAF/GrAF XML generation

### Data Files
1. **queries.cypher** - Sample Cypher queries for analysis
2. **requirements.txt** - Python dependencies
3. **Walkthrough.mp4** - Video demonstration

### Documentation
1. **README.md** - Comprehensive project documentation

## Key Features

- **Universal Script Processing**: Works with any IMSDb HTML URL
- **Character Interaction Analysis**: Extracts dialogue patterns and relationships
- **Interactive Visualization**: Graph and table views with Cytoscape.js
- **Multiple Export Formats**: XML, JSON, LAF/GrAF, and analysis summaries
- **Advanced Querying**: Custom Cypher queries for detailed analysis
- **Character Metrics**: Importance, centrality, interaction patterns

## Analysis Capabilities

### Character Analysis
- Main, supporting, minor character classification
- Speaking vs listening pattern analysis
- Network position and centrality metrics
- Interaction frequency and partner diversity

### Export Options
- **Dialogue XML**: Detailed XML with scenes, speakers, and full dialogue text
- **Interactions XML**: Simple XML with character interaction pairs and scene numbers
- **JSON**: Machine-readable format for API integration
- **LAF/GrAF**: Research-standard linguistic annotation
- **Analysis Summary**: Human-readable character insights

## Database Schema

- **Nodes**: Character entities with properties
- **Relationships**: INTERACTS relationships with scene data
- **Properties**: Character names, scene numbers, interaction types

## Usage

1. Run `python main.py`
2. Open web interface at `http://localhost:5000`
3. Paste IMSDb URL and click "Convert & Visualize"
4. Explore graph visualization and table analysis
5. Download data in preferred format:
   - **Dialogue XML**: For detailed script analysis
   - **Interactions XML**: For network analysis
   - **JSON**: For data processing
   - **LAF/GrAF**: For research applications

---

## Sample Grammar Files

*Note: These files are provided as examples of the data structures and formats used in the project.*

1. **data/forrest_gump_dialogue.xml** - Sample detailed dialogue XML format
2. **data/interactions.xml** - Sample simple interactions XML format
3. **data/interactions.xsd** - XML Schema Definition for validation
4. **data/interactions_lafgraf.xml** - LAF/GrAF format example

---

*For detailed usage instructions and technical documentation, please refer to the main README.md file.* 