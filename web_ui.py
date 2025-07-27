from flask import Flask, request, render_template_string, send_file, jsonify
import requests
from bs4 import BeautifulSoup
import re
import io
from neo4j import GraphDatabase
import xml.etree.ElementTree as ET

app = Flask(__name__)

# --- Neo4j connection ---
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "forrest123"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# Store the last XML in memory for download
last_xml_bytes = None

# --- Parsing logic from imsdb_to_xml.py ---
def fetch_script(url):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        return response.text
    except Exception as e:
        return None

def is_stage_direction(line: str) -> bool:
    line = line.strip()
    return (
        line.startswith("(")
        or line.endswith(")")
        or "EXT." in line or "INT." in line
        or re.match(r"^[A-Z0-9 .]+:$", line)
        or re.match(r"^[A-Z ]+\.$", line)
    )

def parse_dialogue(html, max_scenes=15):
    soup = BeautifulSoup(html, "html.parser")
    pre = soup.find("pre")
    if pre is None:
        return None
    xml = ["<script>\n"]
    scene_id = 1
    in_scene = False
    current_speaker = None
    expecting_dialogue = False
    for raw in pre.get_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(("EXT.", "INT.")):
            if scene_id > max_scenes:
                break
            if in_scene:
                xml.append("    </scene>\n")
            xml.append(f'    <scene id="{scene_id}">\n')
            scene_id += 1
            in_scene = True
            current_speaker = None
            expecting_dialogue = False
            continue
        speaker_match = re.match(
            r"""^\s*([A-Z0-9#&' .]+?)\s*(?:\([^)]+\))?:?\s*$""",
            line,
            re.VERBOSE,
        )
        if in_scene and speaker_match:
            current_speaker = speaker_match.group(1).strip().title()
            expecting_dialogue = True
            continue
        if expecting_dialogue and current_speaker and in_scene:
            if is_stage_direction(line):
                continue
            clean = re.sub(r"\s*\([^)]+\)\s*", " ", line).strip()
            if clean:
                xml.append(f'        <speaker>{current_speaker}</speaker>\n')
                xml.append(f'        <dialogue>{clean}</dialogue>\n')
            expecting_dialogue = False
            current_speaker = None
            continue
    if in_scene:
        xml.append("    </scene>\n")
    xml.append("</script>")
    return "".join(xml)

def extract_interactions_from_xml(xml_str):
    root = ET.fromstring(xml_str)
    interactions = []
    for scene in root.findall(".//scene"):
        scene_id = scene.get("id")
        speakers = scene.findall("speaker")
        for i in range(len(speakers)-1):
            from_speaker = speakers[i].text
            to_speaker = speakers[i+1].text
            interactions.append({
                "from": from_speaker,
                "to": to_speaker,
                "scene": int(scene_id)
            })
    return interactions

def insert_interactions_neo4j(interactions):
    try:
        with driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            for inter in interactions:
                session.run(
                    """
                    MERGE (a:Character {id: $from})
                    MERGE (b:Character {id: $to})
                    MERGE (a)-[r:INTERACTS {scene: $scene}]->(b)
                    """,
                    inter
                )
        return True
    except Exception as e:
        print(f"Neo4j connection error: {e}")
        return False

def get_graph_data():
    try:
        with driver.session() as session:
            nodes = session.run("MATCH (c:Character) RETURN c.id AS id")
            edges = session.run("MATCH (a:Character)-[r:INTERACTS]->(b:Character) RETURN a.id AS source, b.id AS target, r.scene AS scene")
            return {
                "nodes": [{"data": {"id": record["id"]}} for record in nodes],
                "edges": [{"data": {"source": record["source"], "target": record["target"], "scene": record["scene"]}} for record in edges]
            }
    except Exception as e:
        print(f"Neo4j connection error: {e}")
        return {"nodes": [], "edges": []}

@app.route("/", methods=["GET", "POST"])
def index():
    global last_xml_bytes
    message = None
    show_graph = False
    neo4j_available = True
    
    # Check if Neo4j is available
    try:
        with driver.session() as session:
            session.run("RETURN 1")
    except Exception:
        neo4j_available = False
    if request.method == "POST":
        url = request.form.get("url")
        if not url:
            message = "No URL provided."
        else:
            html = fetch_script(url)
            if not html:
                message = "Failed to fetch script from the provided URL."
            else:
                xml = parse_dialogue(html)
                if not xml:
                    message = "Failed to parse script. Is it a valid IMSDb script page?"
                else:
                    interactions = extract_interactions_from_xml(xml)
                    if not insert_interactions_neo4j(interactions):
                        message = """⚠️ Neo4j Database Not Available

The graph visualization feature requires Neo4j to be running. 
Download Neo4j Desktop and create a database with username: neo4j, password: forrest123, port: 7687."""
                        # Don't create XML bytes when Neo4j is not available
                    else:
                        last_xml_bytes = io.BytesIO(xml.encode("utf-8"))
                        last_xml_bytes.seek(0)
                        message = "XML generated and graph created in Neo4j."
                        show_graph = True
    else:
        show_graph = last_xml_bytes is not None and neo4j_available
        if not neo4j_available:
            last_xml_bytes = None  # Clear any existing XML when Neo4j is not available
    return render_template_string('''
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Script to XML Converter & Graph</title>
      <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap" rel="stylesheet">
      <style>
        body {
          background: #f4f6fb;
          font-family: 'Roboto', Arial, sans-serif;
          margin: 0;
          padding: 0;
        }
        .container {
          max-width: 900px;
          margin: 40px auto 0 auto;
          background: #fff;
          border-radius: 16px;
          box-shadow: 0 4px 24px rgba(0,0,0,0.08);
          padding: 32px 36px 36px 36px;
        }
        h1 {
          font-size: 2.2rem;
          font-weight: 700;
          color: #2c3e50;
          margin-bottom: 8px;
        }
        .subtitle {
          color: #6c7a89;
          margin-bottom: 24px;
        }
        form {
          display: flex;
          gap: 12px;
          margin-bottom: 18px;
        }
        input[type="text"] {
          flex: 1;
          padding: 10px 14px;
          border: 1px solid #d1d8e0;
          border-radius: 6px;
          font-size: 1rem;
          background: #f8fafc;
          transition: border 0.2s;
        }
        input[type="text"]:focus {
          border: 1.5px solid #2980b9;
          outline: none;
        }
        input[type="submit"] {
          background: linear-gradient(90deg, #2980b9 0%, #6dd5fa 100%);
          color: #fff;
          border: none;
          border-radius: 6px;
          padding: 10px 24px;
          font-size: 1rem;
          font-weight: 700;
          cursor: pointer;
          box-shadow: 0 2px 8px rgba(41,128,185,0.08);
          transition: background 0.2s;
        }
        input[type="submit"]:hover {
          background: linear-gradient(90deg, #2574a9 0%, #48b1f3 100%);
        }
        .message {
          margin: 12px 0 18px 0;
          padding: 10px 18px;
          border-radius: 6px;
          background: #eafaf1;
          color: #218c5a;
          font-weight: 500;
          border-left: 4px solid #27ae60;
        }
        .error {
          background: #fdecea;
          color: #c0392b;
          border-left: 4px solid #e74c3c;
        }
        .download-link {
          display: inline-block;
          margin-bottom: 18px;
          padding: 8px 18px;
          background: #f1f8ff;
          color: #1565c0;
          border-radius: 6px;
          text-decoration: none;
          font-weight: 500;
          border: 1px solid #b3d1f7;
          transition: background 0.2s, color 0.2s;
        }
        .download-link:hover {
          background: #d0e6fa;
          color: #0d47a1;
        }
        .graph-section {
          margin-top: 32px;
          background: #f8fafc;
          border-radius: 12px;
          box-shadow: 0 2px 8px rgba(41,128,185,0.06);
          padding: 18px 12px 12px 12px;
        }
        #cy {
          width: 100%;
          height: 520px;
          border-radius: 8px;
          background: #fff;
          border: 1.5px solid #e3eaf2;
        }
        footer {
          text-align: center;
          color: #b2bec3;
          font-size: 0.95rem;
          margin: 40px 0 18px 0;
        }
      </style>
    </head>
    <body>
      <div class="container">
        <h1>Movie Script to XML & Graph</h1>
        <div class="subtitle">Paste an IMSDb script URL to generate dialogue XML and visualize character interactions as a network graph.</div>

        <form method="post" action="/">
          <input type="text" name="url" placeholder="e.g. https://imsdb.com/scripts/Forrest-Gump.html" size="60" required>
          <input type="submit" value="Convert & Visualize">
        </form>
        {% if message %}
          <div class="message{% if 'fail' in message.lower() or 'error' in message.lower() or 'no url' in message.lower() or 'neo4j database not available' in message.lower() %} error{% endif %}">{{ message }}</div>
        {% endif %}
        {% if last_xml and neo4j_available %}
          <a class="download-link" href="/download_xml">&#128190; Download XML</a>
        {% endif %}
        {% if show_graph %}
        <div class="graph-section">
          <h2 style="margin-top:0;font-size:1.3rem;color:#1565c0;font-weight:600;">Character Interaction Graph</h2>
          <div id="cy"></div>
        </div>
        
        <div class="query-section" style="margin-top: 32px; background: #f8fafc; border-radius: 12px; box-shadow: 0 2px 8px rgba(41,128,185,0.06); padding: 18px;">
          <h2 style="margin-top:0;font-size:1.3rem;color:#1565c0;font-weight:600;">Custom Cypher Queries</h2>
          <p style="color:#6c7a89;margin-bottom:16px;">Execute custom Cypher queries to analyze character interactions and relationships.</p>
          
          <div style="display: flex; gap: 12px; margin-bottom: 16px;">
            <select id="querySelect" style="padding: 8px 12px; border: 1px solid #d1d8e0; border-radius: 6px; background: #fff; min-width: 200px;">
              <option value="">Select a predefined query...</option>
              <option value="MATCH (c:Character) RETURN c.id AS Character ORDER BY c.id">List all characters</option>
              <option value="MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene ORDER BY r.scene">All interactions by scene</option>
              <option value="MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC">Characters by interaction count</option>
              <option value="MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC LIMIT 5">Top 5 most interactive characters</option>
              <option value="MATCH ()-[r:INTERACTS]->() RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene ORDER BY InteractionsInScene DESC LIMIT 10">Top 10 most active scenes</option>
              <option value="MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, COUNT(r) AS InteractionCount ORDER BY InteractionCount DESC">Most frequent interactions</option>
            </select>
            <button onclick="loadQuery()" style="padding: 8px 16px; background: #2980b9; color: #fff; border: none; border-radius: 6px; cursor: pointer;">Load Query</button>
          </div>
          
          <textarea id="queryInput" placeholder="Enter your Cypher query here..." style="width: 100%; height: 100px; padding: 12px; border: 1px solid #d1d8e0; border-radius: 6px; font-family: monospace; font-size: 14px; resize: vertical; margin-bottom: 12px;"></textarea>
          
          <div style="display: flex; gap: 12px; margin-bottom: 16px;">
            <button onclick="executeQuery()" style="padding: 10px 20px; background: linear-gradient(90deg, #27ae60 0%, #2ecc71 100%); color: #fff; border: none; border-radius: 6px; cursor: pointer; font-weight: 600;">Execute Query</button>
            <button onclick="clearResults()" style="padding: 10px 20px; background: #95a5a6; color: #fff; border: none; border-radius: 6px; cursor: pointer;">Clear Results</button>
          </div>
          
          <div id="queryResults" style="background: #fff; border: 1px solid #d1d8e0; border-radius: 6px; padding: 16px; min-height: 100px; max-height: 400px; overflow-y: auto; display: none;">
            <div id="resultsContent"></div>
          </div>
        </div>
        
        <script src="https://unpkg.com/cytoscape/dist/cytoscape.min.js"></script>
        <script>
        fetch('/graph_data')
          .then(res => res.json())
          .then(data => {
            cytoscape({
              container: document.getElementById('cy'),
              elements: [...data.nodes, ...data.edges],
              style: [
                { selector: 'node', style: { 'label': 'data(id)', 'background-color': '#2980b9', 'color': '#fff', 'text-valign': 'center', 'text-halign': 'center', 'font-size': '18px', 'text-outline-width': 2, 'text-outline-color': '#2980b9' } },
                { selector: 'edge', style: { 'label': 'data(scene)', 'width': 2, 'line-color': '#6dd5fa', 'target-arrow-color': '#6dd5fa', 'target-arrow-shape': 'triangle', 'font-size': '14px', 'curve-style': 'bezier' } },
                { selector: 'edge:selected', style: { 'line-color': '#e74c3c', 'width': 16, 'z-index': 9999, 'target-arrow-color': '#e74c3c', 'opacity': 0.7, 'font-size': '24px', 'text-outline-width': 3, 'text-outline-color': '#fff', 'text-background-color': '#fff', 'text-background-opacity': 0.9, 'text-background-padding': '6px', 'text-rotation': 'autorotate', 'text-margin-y': '-10px' } },
                { selector: 'node.faded', style: { 'opacity': 0.3 } },
                { selector: 'edge:selected text', style: { 'z-index': 10000, 'text-background-color': '#fff', 'text-background-opacity': 1, 'text-background-padding': '8px', 'font-size': '26px', 'font-weight': 'bold' } }
              ],
              layout: {
                name: 'grid', // Changed layout to 'grid' for better spacing
                rows: 3, // Adjust grid rows as needed
                padding: 20
              }
            });
            // Fade nodes when an edge is selected, restore when unselected
            cy.on('select', 'edge', function(e){
              cy.nodes().addClass('faded');
            });
            cy.on('unselect', 'edge', function(e){
              cy.nodes().removeClass('faded');
            });
          });
          
        function loadQuery() {
          const select = document.getElementById('querySelect');
          const textarea = document.getElementById('queryInput');
          if (select.value) {
            textarea.value = select.value;
          }
        }
        
        function executeQuery() {
          const query = document.getElementById('queryInput').value.trim();
          if (!query) {
            alert('Please enter a query');
            return;
          }
          
          fetch('/execute_query', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: query })
          })
          .then(res => res.json())
          .then(data => {
            const resultsDiv = document.getElementById('queryResults');
            const contentDiv = document.getElementById('resultsContent');
            
            if (data.error) {
              contentDiv.innerHTML = `<div style="color: #e74c3c; font-weight: 600;">Error: ${data.error}</div>`;
            } else {
              if (data.results && data.results.length > 0) {
                const keys = Object.keys(data.results[0]);
                let tableHTML = `<div style="margin-bottom: 12px; font-weight: 600; color: #1565c0;">Results (${data.count} records):</div>`;
                tableHTML += '<table style="width: 100%; border-collapse: collapse; font-size: 14px;">';
                tableHTML += '<thead><tr style="background: #f8fafc;">';
                keys.forEach(key => {
                  tableHTML += `<th style="padding: 8px; text-align: left; border: 1px solid #d1d8e0; font-weight: 600;">${key}</th>`;
                });
                tableHTML += '</tr></thead><tbody>';
                
                data.results.forEach(row => {
                  tableHTML += '<tr>';
                  keys.forEach(key => {
                    tableHTML += `<td style="padding: 8px; border: 1px solid #d1d8e0;">${row[key] || ''}</td>`;
                  });
                  tableHTML += '</tr>';
                });
                tableHTML += '</tbody></table>';
                contentDiv.innerHTML = tableHTML;
              } else {
                contentDiv.innerHTML = '<div style="color: #6c7a89;">No results found</div>';
              }
            }
            resultsDiv.style.display = 'block';
          })
          .catch(error => {
            const resultsDiv = document.getElementById('queryResults');
            const contentDiv = document.getElementById('resultsContent');
            contentDiv.innerHTML = `<div style="color: #e74c3c; font-weight: 600;">Error: ${error.message}</div>`;
            resultsDiv.style.display = 'block';
          });
        }
        
        function clearResults() {
          document.getElementById('queryInput').value = '';
          document.getElementById('queryResults').style.display = 'none';
          document.getElementById('resultsContent').innerHTML = '';
        }
        </script>
        {% endif %}
      </div>
      <footer>
        &copy; 2025 Movie Script Parser &middot; Visualization powered by Neo4j & Cytoscape.js
      </footer>
    </body>
    </html>
    ''', message=message, last_xml=last_xml_bytes is not None, show_graph=show_graph, neo4j_available=neo4j_available)

@app.route("/download_xml")
def download_xml():
    global last_xml_bytes
    if not last_xml_bytes:
        return "No XML available.", 400
    last_xml_bytes.seek(0)
    return send_file(
        last_xml_bytes,
        mimetype="application/xml",
        as_attachment=True,
        download_name="script_dialogue.xml"
    )

@app.route("/graph_data")
def graph_data():
    try:
        data = get_graph_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": "Neo4j connection failed", "nodes": [], "edges": []}), 500

@app.route("/execute_query", methods=["POST"])
def execute_query():
    # Check if Neo4j is available
    try:
        with driver.session() as session:
            session.run("RETURN 1")
    except Exception:
        return jsonify({"error": "Neo4j database not available"}), 400
    
    try:
        query = request.json.get("query", "").strip()
        if not query:
            return jsonify({"error": "No query provided"}), 400
        
        with driver.session() as session:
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
            
            return jsonify({
                "success": True,
                "results": records,
                "count": len(records)
            })
    except Exception as e:
        return jsonify({"error": f"Query execution failed: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
