from flask import Flask, request, render_template_string, send_file, jsonify
import requests
from bs4 import BeautifulSoup
import re
import io
from neo4j import GraphDatabase
import xml.etree.ElementTree as ET

app = Flask(__name__)

# --- Neo4j connection ---
# Set your Neo4j credentials here. These must match your Neo4j Desktop setup.
# Default username is 'neo4j'. The password is what you set when creating the database (e.g., 'forrest123').
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"  # Change if your username is different
NEO4J_PASSWORD = "forrest123"  # Change to your actual password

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

def get_graph_data():
    with driver.session() as session:
        nodes = session.run("MATCH (c:Character) RETURN c.id AS id")
        edges = session.run("MATCH (a:Character)-[r:INTERACTS]->(b:Character) RETURN a.id AS source, b.id AS target, r.scene AS scene")
        return {
            "nodes": [{"data": {"id": record["id"]}} for record in nodes],
            "edges": [{"data": {"source": record["source"], "target": record["target"], "scene": record["scene"]}} for record in edges]
        }

@app.route("/", methods=["GET", "POST"])
def index():
    global last_xml_bytes
    message = None
    show_graph = False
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
                    insert_interactions_neo4j(interactions)
                    last_xml_bytes = io.BytesIO(xml.encode("utf-8"))
                    last_xml_bytes.seek(0)
                    message = "XML generated and graph created in Neo4j."
                    show_graph = True
    else:
        # On GET, show graph if data exists
        show_graph = last_xml_bytes is not None
    return render_template_string('''
    <!doctype html>
    <title>Script to XML Converter & Graph</title>
    <h2>Movie Script to XML & Graph</h2>
    <form method="post" action="/">
      Script URL: <input type="text" name="url" size="60" required>
      <input type="submit" value="Convert">
    </form>
    {% if message %}<p>{{ message }}</p>{% endif %}
    {% if last_xml %}
      <a href="/download_xml">Download XML</a><br><br>
    {% endif %}
    {% if show_graph %}
    <div id="cy" style="width: 800px; height: 600px; border: 1px solid #ccc;"></div>
    <script src="https://unpkg.com/cytoscape/dist/cytoscape.min.js"></script>
    <script>
    fetch('/graph_data')
      .then(res => res.json())
      .then(data => {
        cytoscape({
          container: document.getElementById('cy'),
          elements: [...data.nodes, ...data.edges],
          style: [
            { selector: 'node', style: { 'label': 'data(id)', 'background-color': '#0074D9', 'color': '#fff', 'text-valign': 'center', 'text-halign': 'center' } },
            { selector: 'edge', style: { 'label': 'data(scene)', 'width': 2, 'line-color': '#aaa', 'target-arrow-color': '#aaa', 'target-arrow-shape': 'triangle' } }
          ],
          layout: { name: 'cose' }
        });
      });
    </script>
    {% endif %}
    ''', message=message, last_xml=last_xml_bytes is not None, show_graph=show_graph)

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
    data = get_graph_data()
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True) 