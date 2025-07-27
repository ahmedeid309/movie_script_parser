"""
Database operations for the Movie Interaction Graph application.

This module handles all Neo4j database interactions including:
- Connection management
- Character and interaction data insertion
- Graph data retrieval
- Query execution
"""

from neo4j import GraphDatabase
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, INTERACTION_RELATIONSHIP_TYPE, CHARACTER_LABEL


class Neo4jDatabase:
    """Handles all Neo4j database operations."""
    
    def __init__(self):
        """Initialize the Neo4j driver."""
        self.driver = GraphDatabase.driver(
            NEO4J_URI, 
            auth=(NEO4J_USER, NEO4J_PASSWORD)
        )
    
    def test_connection(self):
        """Test if Neo4j database is available."""
        try:
            with self.driver.session() as session:
                session.run("RETURN 1")
            return True
        except Exception as e:
            print(f"Neo4j connection error: {e}")
            return False
    
    def clear_database(self):
        """Clear all nodes and relationships from the database."""
        try:
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
            return True
        except Exception as e:
            print(f"Database clear error: {e}")
            return False
    
    def insert_interactions(self, interactions):
        """
        Insert character interactions into the database.
        
        Args:
            interactions (list): List of interaction dictionaries with 'from', 'to', and 'scene' keys
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with self.driver.session() as session:
                for interaction in interactions:
                    session.run(
                        f"""
                        MERGE (a:{CHARACTER_LABEL} {{id: $from}})
                        MERGE (b:{CHARACTER_LABEL} {{id: $to}})
                        MERGE (a)-[r:{INTERACTION_RELATIONSHIP_TYPE} {{scene: $scene}}]->(b)
                        """,
                        interaction
                    )
            return True
        except Exception as e:
            print(f"Interaction insertion error: {e}")
            return False
    
    def get_graph_data(self):
        """
        Retrieve graph data for visualization.
        
        Returns:
            dict: Dictionary containing nodes and edges for graph visualization
        """
        try:
            with self.driver.session() as session:
                nodes_result = session.run(f"MATCH (c:{CHARACTER_LABEL}) RETURN c.id AS id")
                edges_result = session.run(
                    f"MATCH (a:{CHARACTER_LABEL})-[r:{INTERACTION_RELATIONSHIP_TYPE}]->(b:{CHARACTER_LABEL}) "
                    f"RETURN a.id AS source, b.id AS target, r.scene AS scene"
                )
                
                nodes = [{"data": {"id": record["id"]}} for record in nodes_result]
                edges = [{"data": {"source": record["source"], "target": record["target"], "scene": record["scene"]}} 
                        for record in edges_result]
                
                return {"nodes": nodes, "edges": edges}
        except Exception as e:
            print(f"Graph data retrieval error: {e}")
            return {"nodes": [], "edges": []}
    
    def execute_query(self, query):
        """
        Execute a Cypher query and return results.
        
        Args:
            query (str): Cypher query to execute
            
        Returns:
            dict: Query results with success status and data
        """
        try:
            with self.driver.session() as session:
                result = session.run(query)
                records = []
                
                for record in result:
                    record_dict = {}
                    for key in record.keys():
                        value = record[key]
                        # Convert Neo4j types to JSON serializable
                        if hasattr(value, '__dict__'):
                            record_dict[key] = str(value)
                        else:
                            record_dict[key] = value
                    records.append(record_dict)
                
                return {
                    "success": True,
                    "results": records,
                    "count": len(records)
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"Query execution failed: {str(e)}",
                "results": [],
                "count": 0
            }
    
    def close(self):
        """Close the database connection."""
        if self.driver:
            self.driver.close()


# Global database instance
db = Neo4jDatabase() 