"""
LAF/GrAF (Linguistic Annotation Framework/Graph Annotation Framework) generator.

This module handles the conversion of character interactions to LAF/GrAF XML format,
which is a standardized way to represent linguistic and graph annotations.
"""

import xml.etree.ElementTree as ET
from typing import List, Dict, Tuple
from database import db


class LAFGrafGenerator:
    """Generates LAF/GrAF XML files from character interactions."""
    
    def __init__(self):
        """Initialize the LAF/GrAF generator."""
        self.namespace = "http://www.xces.org/ns/GrAF/1.0/"
        self.nsmap = {"": self.namespace}
    
    def get_interactions_from_database(self) -> List[Dict]:
        """
        Retrieve character interactions from Neo4j database.
        
        Returns:
            List of interaction dictionaries with 'from', 'to', and 'scene' keys
        """
        try:
            # Get all interactions from the database
            result = db.execute_query(
                "MATCH (a:Character)-[r:INTERACTS]->(b:Character) "
                "RETURN a.id AS from, b.id AS to, r.scene AS scene "
                "ORDER BY r.scene, a.id, b.id"
            )
            
            if result["success"]:
                return result["results"]
            else:
                print(f"Database query failed: {result.get('error', 'Unknown error')}")
                return []
                
        except Exception as e:
            print(f"Error retrieving interactions: {e}")
            return []
    
    def get_unique_characters(self, interactions: List[Dict]) -> List[str]:
        """
        Extract unique character names from interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            List of unique character names
        """
        characters = set()
        for interaction in interactions:
            characters.add(interaction["from"])
            characters.add(interaction["to"])
        return sorted(list(characters))
    
    def create_lafgraf_xml(self, interactions: List[Dict]) -> str:
        """
        Create LAF/GrAF XML content from interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            LAF/GrAF XML string
        """
        # Get unique characters
        characters = self.get_unique_characters(interactions)
        
        # Create character ID mapping
        char_to_id = {char: f"n{i+1}" for i, char in enumerate(characters)}
        
        # Build XML
        xml_parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<graph xmlns="{self.namespace}">',
            '  <nodes>'
        ]
        
        # Add nodes (characters)
        for char in characters:
            node_id = char_to_id[char]
            xml_parts.append(f'    <node xml:id="{node_id}"><label>{char}</label></node>')
        
        xml_parts.append('  </nodes>')
        xml_parts.append('  <edges>')
        
        # Add edges (interactions)
        for i, interaction in enumerate(interactions):
            from_char = interaction["from"]
            to_char = interaction["to"]
            scene = interaction["scene"]
            
            from_id = char_to_id[from_char]
            to_id = char_to_id[to_char]
            edge_id = f"e{i+1}"
            
            xml_parts.append(f'    <edge xml:id="{edge_id}" from="{from_id}" to="{to_id}" scene="{scene}"/>')
        
        xml_parts.extend(['  </edges>', '</graph>'])
        
        return '\n'.join(xml_parts)
    
    def generate_lafgraf_from_database(self) -> Tuple[str, str]:
        """
        Generate LAF/GrAF XML from database interactions.
        
        Returns:
            Tuple of (xml_content, message)
        """
        try:
            # Check if database is available
            if not db.test_connection():
                return "", "Neo4j database not available. Please load a script first."
            
            # Get interactions from database
            interactions = self.get_interactions_from_database()
            
            if not interactions:
                return "", "No character interactions found in database. Please load a script first."
            
            # Generate LAF/GrAF XML
            xml_content = self.create_lafgraf_xml(interactions)
            
            # Create summary message
            characters = self.get_unique_characters(interactions)
            message = f"Generated LAF/GrAF XML with {len(characters)} characters and {len(interactions)} interactions."
            
            return xml_content, message
            
        except Exception as e:
            return "", f"Error generating LAF/GrAF XML: {str(e)}"
    
    def generate_lafgraf_from_interactions(self, interactions: List[Dict]) -> str:
        """
        Generate LAF/GrAF XML from provided interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            LAF/GrAF XML string
        """
        return self.create_lafgraf_xml(interactions)


# Global instance
lafgraf_generator = LAFGrafGenerator() 