from flask import Flask, request, render_template_string, send_file, redirect, url_for
import requests
from bs4 import BeautifulSoup
import re
import io

app = Flask(__name__)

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

# --- Flask routes ---
HTML_FORM = '''
<!doctype html>
<title>Script to XML Converter</title>
<h2>Movie Script to XML</h2>
<form method="post" action="/convert">
  Script URL: <input type="text" name="url" size="60" required>
  <input type="submit" value="Convert">
</form>
'''

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_FORM)

@app.route("/convert", methods=["POST"])
def convert():
    url = request.form.get("url")
    if not url:
        return "No URL provided.", 400
    html = fetch_script(url)
    if not html:
        return "Failed to fetch script from the provided URL.", 400
    xml = parse_dialogue(html)
    if not xml:
        return "Failed to parse script. Is it a valid IMSDb script page?", 400
    # Prepare XML as a downloadable file
    xml_bytes = io.BytesIO(xml.encode("utf-8"))
    xml_bytes.seek(0)
    return send_file(
        xml_bytes,
        mimetype="application/xml",
        as_attachment=True,
        download_name="script_dialogue.xml"
    )

if __name__ == "__main__":
    app.run(debug=True) 