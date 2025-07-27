# Movie Interaction Graph

## Available Functionalities

The Movie Interaction Graph provides a comprehensive suite of tools for analyzing movie scripts and character interactions:

### Core Features
- **Script Processing**: Parse movie scripts from any IMSDb HTML URL into structured data
- **Character Interaction Analysis**: Extract and analyze character relationships and dialogue patterns
- **Interactive Graph Visualization**: Visualize character networks using Cytoscape.js
- **Multiple Export Formats**: Download data as XML, JSON, or LAF/GrAF format
- **Database Integration**: Store and query character interactions using Neo4j graph database
- **Advanced Querying**: Execute custom Cypher queries for detailed analysis
- **Character Analysis Summary**: Generate human-readable reports of character dynamics

### Analysis Capabilities
- **Character Importance Classification**: Identify main, supporting, and minor characters
- **Interaction Pattern Analysis**: Analyze dialogue vs monologue patterns
- **Network Centrality**: Calculate character importance in the interaction network
- **Scene Complexity Analysis**: Assess scene activity and character density
- **Relationship Strength**: Measure intensity of character relationships
- **Temporal Pattern Analysis**: Track when interactions occur throughout the story

### Export Options
- **Dialogue XML**: Detailed XML with scenes, speakers, and full dialogue text
- **Interactions XML**: Simple XML with character interaction pairs and scene numbers
- **JSON Format**: Machine-readable JSON for data processing
- **LAF/GrAF Format**: Standardized linguistic annotation format for research
- **Character Analysis Summary**: Human-readable report with key insights

## Brief Overview

The Movie Interaction Graph is a web application that processes movie scripts from IMSDb and provides advanced character interaction analysis. It features a modular architecture designed for maintainability, scalability, and ease of use.

The application transforms raw movie scripts into structured data, extracts character interactions, and provides multiple ways to analyze and visualize the character relationships. Whether you're a researcher studying narrative structure, a writer analyzing character dynamics, or a developer building text analysis tools, this application provides the tools you need.

## How to Run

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

### 4. Quick Start

1. Open the web application in your browser
2. Paste any IMSDb HTML URL (e.g., `https://imsdb.com/scripts/Forrest-Gump.html`)
3. Click "Convert & Visualize"
4. Explore the character interaction graph
5. Use the analysis tools to gain insights

### 5. Walkthrough Video

For a detailed demonstration of the application's features and capabilities, watch the **Walkthrough.mp4** video included in this project. The video provides:

- Step-by-step guide through all functionalities
- Examples of graph and table visualizations and analysis
- Overview of export options and query capabilities

This walkthrough is perfect for new users or anyone wanting to understand the full potential of the Movie Interaction Graph application.

## XML Export Formats

The application generates two different XML formats to serve different use cases:

### Dialogue XML Format
**Purpose**: Detailed script analysis with full dialogue content
**Use Case**: When you need the complete dialogue text and scene structure

**Structure**:
```xml
<script>
    <scene id="1">
        <speaker>Forrest</speaker>
        <dialogue>Hello. My name's Forrest Gump.</dialogue>
        <speaker>Black Woman</speaker>
        <dialogue>My feet hurt.</dialogue>
    </scene>
</script>
```

**Features**:
- Complete dialogue text for each character
- Scene-by-scene organization
- Speaker identification
- Full script content preservation

### Interactions XML Format
**Purpose**: Simple character interaction mapping
**Use Case**: When you need just the interaction patterns without dialogue text

**Structure**:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<interactions>
  <interaction from="Forrest" to="Black Woman" scene="1"/>
  <interaction from="Black Woman" to="Forrest" scene="1"/>
</interactions>
```

**Features**:
- Character interaction pairs only
- Scene numbers for each interaction
- Compact and lightweight
- Perfect for network analysis

### When to Use Each Format

| Format | Best For | File Size | Content |
|--------|----------|-----------|---------|
| **Dialogue XML** | Script analysis, dialogue research, content preservation | Larger | Full dialogue text, scenes, speakers |
| **Interactions XML** | Network analysis, graph visualization, pattern recognition | Smaller | Interaction pairs only |

## Project Structure

```
movie_script_parser/
├── main.py                # Main entry point
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── Walkthrough.mp4        # Video demonstration of the application
├── queries.cypher         # Sample Cypher queries for graph and table analysis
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
│   ├── *.html           # Sample HTML scripts
│   ├── *.png            # Graph screenshots
│   └── *.dump           # Database dumps
└── docs/                 # Documentation
    ├── *.pdf            # Project documents
    └── *.txt            # Log files and notes
```

## Detailed Module Documentation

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
- `parse_dialogue(html, max_scenes)`: Parse HTML into detailed dialogue XML
- `extract_interactions_from_xml(xml_str)`: Extract character interactions from dialogue XML
- `create_interactions_xml(interactions)`: Generate simple interactions XML format
- `process_script_url(url, max_scenes)`: Complete processing pipeline (returns both XML formats)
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
- `GET /download_xml`: Download detailed dialogue XML file
- `GET /download_interactions_xml`: Download simple interactions XML file
- `GET /download_json`: Download generated JSON file
- `GET /graph_data`: API endpoint for graph data
- `GET /interactions`: Interactions analysis page
- `GET /lafgraf`: LAF/GrAF format page
- `GET /download_lafgraf`: Download LAF/GrAF XML file
- `POST /execute_query`: Execute Cypher queries

### 6. `src/app.py` - Main Application

**Purpose**: Entry point and application factory.

**Key Features**:
- Flask application creation and configuration
- Route registration
- Server startup and shutdown
- Database connection cleanup

### 7. `src/lafgraf_generator.py` - LAF/GrAF Generator

**Purpose**: Generates LAF/GrAF XML format from character interactions with comprehensive annotations and metadata.

**Key Features**:
- Convert character interactions to LAF/GrAF format
- Generate standardized XML with proper namespaces
- Support for both database and direct interaction input
- Comprehensive character and interaction analysis
- Statistical analysis and network metrics
- Multiple annotation types for deep insights

**Main Classes**:
- `LAFGrafGenerator`: Main generator class

**Key Methods**:
- `generate_lafgraf_from_database()`: Generate from Neo4j database
- `generate_lafgraf_from_interactions()`: Generate from interaction list
- `create_lafgraf_xml()`: Create comprehensive XML with all annotations
- `analyze_characters()`: Character analysis using statistical patterns
- `analyze_interactions()`: Interaction analysis using relationship metrics
- `analyze_scenes()`: Scene analysis using complexity metrics
- `generate_character_analysis_summary()`: Generate human-readable summary
- `generate_json_from_database()`: Generate JSON format
- `create_json_from_interactions()`: Create JSON from interaction data

**Annotations and Metadata**:

#### Character Node Annotations:
- **`importance`**: Character role classification
  - `main`: Top 20% of interactions (primary characters)
  - `supporting`: Top 40% of interactions (secondary characters)
  - `minor`: Remaining characters (background characters)

- **`role`**: Interaction pattern classification
  - `active_speaker`: Speaks significantly more than listens
  - `passive_listener`: Listens significantly more than speaks
  - `balanced`: Balanced speaking and listening

- **`interaction_frequency`**: Activity level classification
  - `high`: Top 60% of interactions
  - `medium`: Top 30% of interactions
  - `low`: Remaining characters

- **`network_position`**: Centrality in character network
  - `hub`: High centrality (≥0.7) - central to the story
  - `connector`: Medium centrality (≥0.3) - connects other characters
  - `isolated`: Low centrality (<0.3) - peripheral characters

- **`scene_distribution`**: Character's presence across scenes
  - `consistent`: Appears in ≥70% of scenes
  - `moderate`: Appears in ≥30% of scenes
  - `sporadic`: Appears in <30% of scenes

- **`partner_diversity`**: Variety of interaction partners
  - `high`: Interacts with ≥70% of other characters
  - `medium`: Interacts with ≥30% of other characters
  - `low`: Interacts with <30% of other characters

#### Character Node Metadata:
- **`total_interactions`**: Total number of interactions involving this character
- **`scenes_appeared`**: Number of scenes where character appears
- **`unique_partners`**: Number of different characters interacted with
- **`centrality_score`**: Network centrality value (0.0-1.0)
- **`speaking_parts`**: Number of times character initiates dialogue
- **`listening_parts`**: Number of times character receives dialogue

#### Interaction Edge Annotations:
- **`type`**: Interaction classification
  - `dialogue`: Conversation between different characters
  - `monologue`: Self-talk or internal dialogue

- **`reciprocity`**: Interaction direction analysis
  - `mutual`: Both characters interact with each other
  - `one_sided`: Only one character initiates interactions
  - `self_interaction`: Character talking to themselves

- **`temporal_pattern`**: When interactions occur in the story
  - `early`: Interactions in first third of scenes
  - `middle`: Interactions in middle third of scenes
  - `late`: Interactions in final third of scenes

- **`relationship_strength`**: Intensity of character relationship
  - `strong`: >15 interactions between characters
  - `moderate`: 8-15 interactions between characters
  - `weak`: <8 interactions between characters

- **`relationship_type`**: Frequency of character interactions
  - `frequent`: Characters interact in >5 scenes together
  - `occasional`: Characters interact in 2-5 scenes together
  - `brief`: Characters interact in only 1 scene together

#### Interaction Edge Metadata:
- **`interaction_id`**: Unique identifier for the interaction
- **`scene_complexity`**: Complexity of the scene where interaction occurs
  - `complex`: >5 characters in scene
  - `moderate`: 3-5 characters in scene
  - `simple`: 1-2 characters in scene

- **`scene_activity`**: Activity level of the scene
  - `high_activity`: >20 interactions in scene
  - `medium_activity`: 10-20 interactions in scene
  - `low_activity`: <10 interactions in scene

- **`interaction_count`**: Total interactions between these characters
- **`scenes_together`**: Number of scenes where both characters appear

#### Document Metadata:
- **`network_density`**: Overall character network connectivity
  - `dense`: ≥50% of possible character connections exist
  - `moderate`: 20-50% of possible connections exist
  - `sparse`: <20% of possible connections exist

- **`character_coverage`**: Percentage of characters that participate in interactions
- **`average_centrality`**: Average centrality score across all characters
- **`processing_timestamp`**: When the analysis was performed
- **`analysis_version`**: Version of the analysis algorithm used

## Usage Guide

### 1. Script Processing

1. Open the web application
2. Paste any IMSDb HTML URL (e.g., `https://imsdb.com/scripts/Forrest-Gump.html`)
3. Click "Convert & Visualize"
4. View the generated character interaction graph
5. Download the XML or JSON file if needed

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

The application supports custom Neo4j Cypher queries. You can find sample queries in the `queries.cypher` file to try different analysis patterns:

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

**Try the queries from `queries.cypher`** for more advanced analysis patterns and examples.

## Architecture Benefits

### 1. Maintainability
- Each module has a single responsibility
- Straightforward to locate and fix bugs
- Clear separation of concerns

### 2. Testability
- Individual modules can be tested in isolation
- Mock dependencies for unit testing
- Easier to write comprehensive tests

### 3. Scalability
- Straightforward to add new features
- Modular design supports team development
- Clear interfaces between components

### 4. Reusability
- Database operations can be reused
- Script parsing logic is independent
- Templates can be modified without affecting logic

### 5. Configuration Management
- Centralized configuration
- Straightforward to modify settings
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

The modular architecture makes it straightforward to add new features:

1. **Additional Data Sources**: Add support for other script websites
2. **Advanced Analytics**: Implement more sophisticated character analysis
3. **Export Formats**: Add support for CSV or other formats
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
