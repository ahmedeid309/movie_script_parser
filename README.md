# Movie Script Parser

## Overview

The Movie Script Parser is a web application that processes movie scripts from IMSDb and provides advanced character interaction analysis. It features a modular architecture designed for maintainability, scalability, and ease of use.

## Features

- **Script Processing**: Parse movie scripts from IMSDb URLs
- **XML Generation**: Convert scripts to structured XML format
- **Character Analysis**: Extract and visualize character interactions
- **Graph Visualization**: Interactive network graphs using Cytoscape.js
- **Database Integration**: Neo4j graph database for relationship analysis
- **Query Interface**: Custom Cypher queries for advanced analysis
- **LAF/GrAF Integration**: Generate standardized linguistic annotation format
- **Modern UI**: Responsive web interface with modern design

## Project Structure

```
movie_script_parser/
├── main.py                # Main entry point
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── src/                  # Source code
│   ├── app.py            # Flask application
│   ├── config.py         # Configuration settings
│   ├── database.py       # Database operations
│   ├── script_parser.py  # Script parsing logic
│   ├── templates.py      # HTML templates
│   ├── routes.py         # Flask routes
│   └── lafgraf_generator.py # LAF/GrAF XML generator
├── data/                 # Data files
│   ├── *.xml            # Generated XML files
│   ├── *.json           # JSON data files
│   ├── *.cypher         # Cypher query files
│   ├── *.html           # Sample HTML scripts
│   ├── *.png            # Graph screenshots
│   └── *.dump           # Database dumps
├── docs/                 # Documentation
│   ├── *.pdf            # Project documents
│   └── *.txt            # Log files and notes
└── examples/             # Example scripts
    ├── imsdb_to_xml.py  # Legacy script parser
    ├── interaction_extraction.py # Interaction extraction
    └── xml_to_json.xsl  # XSL transformation
```

## Module Documentation

### 1. `src/config.py` - Configuration Management

**Purpose**: Centralizes all configuration settings and constants.

**Key Features**:
- Neo4j database connection settings
- Flask application configuration
- Script parsing parameters
- Graph visualization settings

**Configuration Options**:
- `NEO4J_URI`: Database connection string
- `NEO4J_USER`: Database username
- `NEO4J_PASSWORD`: Database password
- `MAX_SCENES_DEFAULT`: Maximum scenes to parse (default: 15)
- `GRAPH_HEIGHT`: Height of graph visualization
- `FLASK_DEBUG`: Enable/disable debug mode
- `FLASK_HOST`: Server host address
- `FLASK_PORT`: Server port number

### 2. `src/database.py` - Database Operations

**Purpose**: Handles all Neo4j database interactions.

**Key Features**:
- Database connection management
- Character and interaction data insertion
- Graph data retrieval for visualization
- Cypher query execution
- Error handling and connection testing

**Main Classes**:
- `Neo4jDatabase`: Main database handler class

**Key Methods**:
- `test_connection()`: Check if database is available
- `insert_interactions(interactions)`: Insert character interactions
- `get_graph_data()`: Retrieve data for graph visualization
- `execute_query(query)`: Execute custom Cypher queries
- `clear_database()`: Clear all data from database

### 3. `src/script_parser.py` - Script Processing

**Purpose**: Handles script fetching, parsing, and interaction extraction.

**Key Features**:
- Fetch scripts from IMSDb URLs
- Parse HTML scripts into structured dialogue
- Generate XML output
- Extract character interactions
- Stage direction detection

**Main Functions**:
- `fetch_script(url)`: Download script from URL
- `parse_dialogue(html, max_scenes)`: Parse HTML into XML
- `extract_interactions_from_xml(xml_str)`: Extract character interactions
- `process_script_url(url, max_scenes)`: Complete processing pipeline
- `is_stage_direction(line)`: Detect stage directions

### 4. `src/templates.py` - HTML Templates

**Purpose**: Contains all HTML templates and styling.

**Key Features**:
- Main page template with form and graph visualization
- Interactions analysis page template
- Responsive CSS styling
- JavaScript for graph interaction
- Predefined query options

**Templates**:
- `MAIN_PAGE_TEMPLATE`: Main application page
- `INTERACTIONS_PAGE_TEMPLATE`: Analysis and query page

**Features**:
- Modern, responsive design
- Interactive graph visualization using Cytoscape.js
- Query interface for Neo4j Cypher queries
- Error handling and user feedback

### 5. `src/routes.py` - Flask Route Handlers

**Purpose**: Defines all web routes and request handling.

**Key Features**:
- Route registration and management
- Request processing and response generation
- File download handling
- API endpoints for graph data and queries
- Error handling and validation

**Routes**:
- `GET/POST /`: Main page with script processing
- `GET /download_xml`: Download generated XML file
- `GET /graph_data`: API endpoint for graph data
- `GET /interactions`: Interactions analysis page
- `POST /execute_query`: Execute Cypher queries

### 6. `src/app.py` - Main Application

**Purpose**: Entry point and application factory.

**Key Features**:
- Flask application creation and configuration
- Route registration
- Server startup and shutdown
- Database connection cleanup

### 7. `src/lafgraf_generator.py` - LAF/GrAF Generator

**Purpose**: Generates LAF/GrAF XML format from character interactions.

**Key Features**:
- Convert character interactions to LAF/GrAF format
- Generate standardized XML with proper namespaces
- Support for both database and direct interaction input
- Structured representation of character relationships

**Main Classes**:
- `LAFGrafGenerator`: Main generator class

**Key Methods**:
- `generate_lafgraf_from_database()`: Generate from Neo4j database
- `generate_lafgraf_from_interactions()`: Generate from interaction list
- `create_lafgraf_xml()`: Create XML content

## Installation and Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Neo4j Database Setup

1. Download and install Neo4j Desktop
2. Create a new database
3. Set username: `neo4j`
4. Set password: `forrest123`
5. Ensure database is running on port 7687

### 3. Run the Application

```bash
python main.py
```

The application will be available at `http://localhost:5000`

## Usage Guide

### 1. Basic Script Processing

1. Open the web application
2. Paste an IMSDb script URL (e.g., `https://imsdb.com/scripts/Forrest-Gump.html`)
3. Click "Convert & Visualize"
4. View the generated character interaction graph
5. Download the XML file if needed

### 2. Advanced Analysis

1. Click "Go to Interactions Analysis"
2. Use predefined queries or write custom Cypher queries
3. Analyze character interactions in table format
4. Modify graph visualization with custom queries

### 3. LAF/GrAF Format

1. Click "View LAF/GrAF Format"
2. View generated LAF/GrAF XML with character interactions
3. Download the standardized XML format
4. Use for computational linguistics research

### 4. Custom Queries

The application supports custom Neo4j Cypher queries:

**Example Queries**:
```cypher
-- List all characters
MATCH (c:Character) RETURN c.id AS Character ORDER BY c.id

-- Most interactive characters
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS Interactions 
ORDER BY Interactions DESC LIMIT 5

-- Interactions per scene
MATCH ()-[r:INTERACTS]->() 
RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene 
ORDER BY r.scene
```

## Architecture Benefits

### 1. Maintainability
- Each module has a single responsibility
- Easy to locate and fix bugs
- Clear separation of concerns

### 2. Testability
- Individual modules can be tested in isolation
- Mock dependencies for unit testing
- Easier to write comprehensive tests

### 3. Scalability
- Easy to add new features
- Modular design supports team development
- Clear interfaces between components

### 4. Reusability
- Database operations can be reused
- Script parsing logic is independent
- Templates can be modified without affecting logic

### 5. Configuration Management
- Centralized configuration
- Easy to modify settings
- Environment-specific configurations

## Troubleshooting

### Common Issues:

1. **Neo4j Connection Failed**
   - Ensure Neo4j is running
   - Check credentials in `src/config.py`
   - Verify port 7687 is accessible

2. **Script Parsing Errors**
   - Verify the URL is a valid IMSDb script
   - Check internet connection
   - Review script format compatibility

3. **Graph Not Displaying**
   - Check browser console for JavaScript errors
   - Verify Cytoscape.js is loading
   - Ensure graph data is being returned

### Debug Mode:
Set `FLASK_DEBUG = True` in `src/config.py` for detailed error messages.

## Future Enhancements

The modular architecture makes it easy to add new features:

1. **Additional Data Sources**: Add support for other script websites
2. **Advanced Analytics**: Implement more sophisticated character analysis
3. **Export Formats**: Add support for JSON, CSV, or other formats
4. **User Authentication**: Add user accounts and saved scripts
5. **API Endpoints**: Create RESTful API for external integrations

## Contributing

When contributing to the project:

1. Follow the modular structure
2. Add appropriate documentation
3. Update configuration as needed
4. Test all modules independently
5. Maintain separation of concerns

## Dependencies

- **Flask**: Web framework
- **Neo4j**: Graph database driver
- **BeautifulSoup**: HTML parsing
- **Requests**: HTTP requests
- **Cytoscape.js**: Graph visualization (client-side)

This application provides a comprehensive solution for movie script analysis and character interaction visualization, built with modern web technologies and a scalable modular architecture.
