# ForrestDB User Guide  
*Movie Quote Networks with LAF/GrAF Project*  
*MovieInteractionGraph*  
*Version: June 21, 2025*  

## Introduction  
Welcome to **ForrestDB**, a Neo4j database containing a small sample of character interaction networks from *Forrest Gump*. This project, developed for the Text Technology course at Universität Stuttgart, includes nodes (Doctor, Forrest, Mrs. Gump, Nurse) and relationships (e.g., Forrest->Nurse, Scene 1). This guide helps you set up and explore the database.

## Contents  
- `forrestdb.dump`: Database dump file to import into Neo4j.  
- `queries.cypher`: Predefined Cypher queries to test the network.  
- `README.md`: Detailed step-by-step setup and testing guide.  
- `interactions.json`: JSON file with interaction data for manual import.  
- `import.cypher`: Cypher script to import `interactions.json`.  
- Additional files for project snapshot (see "Purpose of Each File" section).

## Setup Instructions  
1. **Install Neo4j Desktop**:  
   - Download from [https://neo4j.com/download/](https://neo4j.com/download/).  
   - Install and launch the application.  

2. **Import ForrestDB**:  
   - Create a new project (e.g., "ForrestGump").  
   - Add a local DBMS, name it "ForrestDB", and set a password (e.g., "forrest123").  
   - Import `forrestdb.dump` via File > Import > Database.  
   - Start the database and open Neo4j Browser ([http://localhost:7474/browser/](http://localhost:7474/browser/)).  
   - Log in with username `neo4j` and your chosen password.
  
3. **Very Important**
   - Install a plugin called "APAC"
   - Run the following command to use the database `:use forrestdb`

4. **Explore the Data**:  
   - Use the queries from `queries.cypher` to run commands.  
   - Visualize the network with the provided graph queries.  

## What You Can Do  
- **View Characters**: See all 4 characters (Doctor, Forrest, Mrs. Gump, Nurse).  
- **Query Interactions**: Explore 6 relationships (e.g., Forrest->Nurse, Scene 1).  
- **Visualize the Graph**: Display the network in Neo4j Browser’s Graph tab.  
- **Analyze Connections**: Identify the most connected character (e.g., Mrs. Gump).  
## Sample Queries

### Forrest Gump Queries

#### Graph View
1. All characters: `MATCH (c:Character) RETURN c;`  
   - Returns all 4 characters (e.g., Doctor, Forrest, Mrs. Gump, Nurse).
2. All interactions: `MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1, r, c2;`  
   - Displays all 6 relationships.
3. Forrest’s interactions: `MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN c, r, other;`  
   - Shows Forrest's specific interactions.
4. All relationships: `MATCH ()-[r:INTERACTS]->() RETURN r;`  
   - Lists detailed relationship data.

#### Table View
1. Character list: `MATCH (c:Character) RETURN c.id AS Character;`  
   - Lists all character IDs.
2. Interaction details: `MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene;`  
   - Details interactions by scene.
3. Forrest’s connections: `MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN other.id AS InteractedWith, r.scene AS Scene;`  
   - Shows Forrest's interaction partners.
4. Most connected: `MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC LIMIT 1;`  
   - Identifies the most interactive character.

### The Shawshank Redemption Queries

#### Graph View
1. All characters: `MATCH (c:Character) WHERE c.movie = "The Shawshank Redemption" RETURN c;`  
   - Returns all characters for the movie.
2. All interactions: `MATCH (c1:Character)-[r:INTERACTS {movie: "The Shawshank Redemption"}]->(c2:Character) RETURN c1, r, c2;`  
   - Shows movie-specific interactions.
3. Andy’s interactions: `MATCH (c:Character {id: "Andy"})-[r:INTERACTS]->(other) WHERE c.movie = "The Shawshank Redemption" RETURN c, r, other;`  
   - Displays Andy's interactions.

#### Table View
1. Character list: `MATCH (c:Character) WHERE c.movie = "The Shawshank Redemption" RETURN c.id AS Character;`  
   - Lists characters by movie.
2. Interaction details: `MATCH (c1:Character)-[r:INTERACTS {movie: "The Shawshank Redemption"}]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene;`  
   - Details interactions by scene.
3. Andy’s connections: `MATCH (c:Character {id: "Andy"})-[r:INTERACTS]->(other) WHERE c.movie = "The Shawshank Redemption" RETURN other.id AS InteractedWith, r.scene AS Scene;`  
   - Shows Andy's interaction partners.

### The Godfather Queries

#### Graph View
1. All characters: `MATCH (c:Character) WHERE c.movie = "The Godfather" RETURN c;`  
   - Returns all characters for the movie.
2. All interactions: `MATCH (c1:Character)-[r:INTERACTS {movie: "The Godfather"}]->(c2:Character) RETURN c1, r, c2;`  
   - Shows movie-specific interactions.
3. Michael’s interactions: `MATCH (c:Character {id: "Michael"})-[r:INTERACTS]->(other) WHERE c.movie = "The Godfather" RETURN c, r, other;`  
   - Displays Michael's interactions.

#### Table View
1. Character list: `MATCH (c:Character) WHERE c.movie = "The Godfather" RETURN c.id AS Character;`  
   - Lists characters by movie.
2. Interaction details: `MATCH (c1:Character)-[r:INTERACTS {movie: "The Godfather"}]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene;`  
   - Details interactions by scene.
3. Michael’s connections: `MATCH (c:Character {id: "Michael"})-[r:INTERACTS]->(other) WHERE c.movie = "The Godfather" RETURN other.id AS InteractedWith, r.scene AS Scene;`  
   - Shows Michael's interaction partners.

## Purpose of Each File  
This section explains the role of each file in the folder:  

- **`forrestdb.dump`**: A dump file containing the Neo4j database with 4 nodes and 6 relationships, used to import the *Forrest Gump* interaction network into Neo4j Desktop.  
- **`relate.project.json`**: A configuration file for Neo4j Desktop, storing project settings to help manage the ForrestDB environment.  
- **`queries.cypher`**: A text file with four Cypher queries to explore the network (e.g., list characters, interactions, Forrest’s connections, and most connected character).  
- **`readme.md`**: This file, providing an overview, setup instructions, sample queries, and file purposes.  
- **`interactions.json`**: A JSON file containing the interaction data (nodes and edges) for manual import into Neo4j using `import.cypher`.  
- **`import.cypher`**: A Cypher script used to load `interactions.json` into the Neo4j database, creating the graph structure.  
- **`interactions.xsd`**: An XML Schema file defining the structure of the interactions XML data.  
- **`xml_to_json.xsl`**: An XSLT stylesheet used to transform `interactions.xml` into `interactions.json` for Neo4j import.  
- **`forrest_gump_dialogue.xml`**: A small sample of the original dialogue XML, showing the collect phase data (e.g., Scene 1).  
- **`interactions.xml`**: A small sample of the interactions XML, representing the prepare phase data.  
- **`interactions_lafgraf.xml`**: A small sample of the LAF/GrAF-annotated XML, demonstrating the annotation process.  
- **`module4_log.txt`**: A log file documenting the project steps, from import to visualization.  
- **`presentation_overview.txt`**: A one-page summary of the project, covering collect, prepare, access, and extension phases.  
- **`Graph_Query_Sample.png`**: A screenshot of the network graph, visualizing the 4 nodes and 6 edges.  
- **`Table_Query_Sample.png`**: A screenshot of the database visualized in table format.  
- **`presentation_slides.pdf`**: The final slides for the seven-minute presentation, summarizing the project.  
- **`imsdb_to_xml.py`**: A python script to scrape and parse the Movie Script from IMSDB to xml format.  
- **`interaction_extraction.py`**: A python script to extract from forrest_gump_dialogue.xml the interactions.xml.  

## Notes  
- **Security**: Change the default password after first login.  
- **Usage**: For educational purposes only; *Forrest Gump* data is under fair use.  
- **Support**: Contact st196462@stud.uni-stuttgart.de for assistance or report issues.  

## Acknowledgments  
Developed by Shehabeldin Solyman, Ahmed Eid, Ziad Elsherif for the Text Technology course, Universität Stuttgart, 2025.  
