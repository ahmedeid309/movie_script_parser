"""
Flask routes for the Movie Interaction Graph application.

This module contains all route handlers for the web application,
including the main page, API endpoints, and file downloads.
"""

import io
from flask import request, render_template_string, send_file, jsonify
from database import db
from script_parser import process_script_url
from templates import MAIN_PAGE_TEMPLATE, INTERACTIONS_PAGE_TEMPLATE, LAFGRAF_PAGE_TEMPLATE
from config import XML_DOWNLOAD_FILENAME, XML_MIMETYPE
from lafgraf_generator import lafgraf_generator

# Global variables to store the last XML content for download
last_dialogue_xml = None
last_interactions_xml = None


def register_routes(app):
    """Register all routes with the Flask application."""
    
    @app.route("/", methods=["GET", "POST"])
    def index():
        """Main page route - handles script URL submission and displays results."""
        global last_dialogue_xml, last_interactions_xml
        message = None
        show_graph = False
        neo4j_available = db.test_connection()
        
        if request.method == "POST":
            url = request.form.get("url")
            if not url:
                message = "No URL provided."
            else:
                dialogue_xml, interactions_xml, interactions, message = process_script_url(url)
                
                if dialogue_xml and interactions:
                    # Check if database is available before attempting operations
                    if not neo4j_available:
                        message = """Neo4j Database Not Available

The graph visualization feature requires Neo4j to be running. 
Download Neo4j Desktop and create a database with username: neo4j, password: forrest123, port: 7687."""
                    else:
                        # Clear existing database before inserting new interactions
                        # This ensures each new movie script replaces the previous one
                        if not db.clear_database():
                            message = "Failed to clear existing database data."
                        elif not db.insert_interactions(interactions):
                            message = "Failed to insert interactions into database."
                        else:
                            # Store both XML formats for download
                            last_dialogue_xml = dialogue_xml
                            last_interactions_xml = interactions_xml
                            message = "Database cleared and new movie script loaded. Both XML formats generated and graph created in Neo4j."
                            show_graph = True
        else:
            # GET request - show existing graph if available
            show_graph = last_dialogue_xml is not None and neo4j_available
            if not neo4j_available:
                last_dialogue_xml = None  # Clear any existing XML when Neo4j is not available
                last_interactions_xml = None
        
        return render_template_string(
            MAIN_PAGE_TEMPLATE,
            message=message,
            last_xml=last_dialogue_xml is not None,
            show_graph=show_graph,
            neo4j_available=neo4j_available
        )

    @app.route("/download_xml")
    def download_xml():
        """Download the generated dialogue XML file."""
        global last_dialogue_xml
        if not last_dialogue_xml:
            return "No dialogue XML available.", 400
        
        # Create a new BytesIO object for this download
        dialogue_xml_bytes = io.BytesIO(last_dialogue_xml.encode("utf-8"))
        dialogue_xml_bytes.seek(0)
        
        return send_file(
            dialogue_xml_bytes,
            mimetype=XML_MIMETYPE,
            as_attachment=True,
            download_name="dialogue.xml"
        )

    @app.route("/download_interactions_xml")
    def download_interactions_xml():
        """Download the generated simple interactions XML file."""
        global last_interactions_xml
        if not last_interactions_xml:
            return "No interactions XML available.", 400
        
        # Create a new BytesIO object for this download
        interactions_xml_bytes = io.BytesIO(last_interactions_xml.encode("utf-8"))
        interactions_xml_bytes.seek(0)
        
        return send_file(
            interactions_xml_bytes,
            mimetype=XML_MIMETYPE,
            as_attachment=True,
            download_name="interactions.xml"
        )

    @app.route("/download_json")
    def download_json():
        """Download the generated JSON file."""
        if not db.test_connection():
            return "Neo4j database not available.", 400
        
        json_content = lafgraf_generator.generate_json_from_database()
        
        if not json_content:
            return "No JSON data available.", 400
        
        # Create bytes object for download
        json_bytes = io.BytesIO(json_content.encode("utf-8"))
        json_bytes.seek(0)
        
        return send_file(
            json_bytes,
            mimetype="application/json",
            as_attachment=True,
            download_name="character_interactions.json"
        )

    @app.route("/graph_data")
    def graph_data():
        """API endpoint to get graph data for visualization."""
        try:
            data = db.get_graph_data()
            return jsonify(data)
        except Exception as e:
            return jsonify({"error": "Neo4j connection failed", "nodes": [], "edges": []}), 500

    @app.route("/interactions")
    def interactions_page():
        """Interactions analysis page route."""
        neo4j_available = db.test_connection()
        
        return render_template_string(
            INTERACTIONS_PAGE_TEMPLATE,
            neo4j_available=neo4j_available
        )

    @app.route("/execute_query", methods=["POST"])
    def execute_query():
        """API endpoint to execute Cypher queries."""
        # Check if Neo4j is available
        if not db.test_connection():
            return jsonify({"error": "Neo4j database not available"}), 400
        
        try:
            query = request.json.get("query", "").strip()
            if not query:
                return jsonify({"error": "No query provided"}), 400
            
            result = db.execute_query(query)
            
            if result["success"]:
                return jsonify(result)
            else:
                return jsonify({"error": result["error"]}), 500
                
        except Exception as e:
            return jsonify({"error": f"Query execution failed: {str(e)}"}), 500

    @app.route("/lafgraf")
    def lafgraf_page():
        """LAF/GrAF page route."""
        neo4j_available = db.test_connection()
        
        # Generate LAF/GrAF XML if database is available
        lafgraf_xml = ""
        lafgraf_message = ""
        if neo4j_available:
            lafgraf_xml, lafgraf_message = lafgraf_generator.generate_lafgraf_from_database()
        
        return render_template_string(
            LAFGRAF_PAGE_TEMPLATE,
            neo4j_available=neo4j_available,
            lafgraf_xml=lafgraf_xml,
            lafgraf_message=lafgraf_message
        )


    @app.route("/download_lafgraf")
    def download_lafgraf():
        """Download the generated LAF/GrAF XML file."""
        if not db.test_connection():
            return "Neo4j database not available.", 400
        
        lafgraf_xml, message = lafgraf_generator.generate_lafgraf_from_database()
        
        if not lafgraf_xml:
            return message, 400
        
        # Create bytes object for download
        lafgraf_bytes = io.BytesIO(lafgraf_xml.encode("utf-8"))
        lafgraf_bytes.seek(0)
        
        return send_file(
            lafgraf_bytes,
            mimetype="application/xml",
            as_attachment=True,
            download_name="character_interactions_lafgraf.xml"
        ) 