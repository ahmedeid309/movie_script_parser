import requests
from bs4 import BeautifulSoup
import re
import sys

# URL for Forrest Gump script
url = "https://imsdb.com/scripts/Forrest-Gump.html"

def fetch_script(url):
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching URL: {e}")
        try:
            with open("forrest_gump.html", "r", encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError:
            print("Local file not found. Exiting.")
            sys.exit(1)

def is_stage_direction(line):
    """Check if a line is a stage direction or narrative."""
    line = line.strip()
    return (
        line.startswith("(") or line.endswith(")") or
        "EXT." in line or "INT." in line or
        re.match(r"^[A-Za-z\s]+\.$", line) or  # e.g., "Forrest walks."
        len(line.split()) > 10 and '"' not in line  # Long narrative
    )

# ... imports and url stay the same ...

def parse_dialogue(html):
    soup = BeautifulSoup(html, "html.parser")
    pre_tag = soup.find("pre")
    if not pre_tag:
        print("Error: No <pre> tag found.")
        sys.exit(1)

    xml_output = ["<script>\n"]
    scene_id = 1
    current_speaker = None
    dialogue = []
    in_scene = False

    lines = pre_tag.text.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # ---------- SCENE HEADING ----------
        if line.startswith(("EXT.", "INT.")) and scene_id <= 15:
            if in_scene:
                # flush any leftover dialogue from the previous scene
                if current_speaker and dialogue:
                    xml_output.append(f'        <speaker>{current_speaker}</speaker>\n')
                    xml_output.append(f'        <dialogue>{" ".join(dialogue).strip()}</dialogue>\n')
                    dialogue = []

                # ALWAYS close the previous scene, even if it was empty
                xml_output.append("    </scene>\n")

            # open a new scene
            xml_output.append(f'    <scene id="{scene_id}">\n')
            scene_id += 1
            in_scene = True
            current_speaker = None
            continue

        # ---------- SPEAKER ----------
        speaker_match = re.match(r"^\s*([A-Z\s\.]+):?\s*$", line)
        if speaker_match and in_scene:
            speaker = speaker_match.group(1).strip().title()
            if current_speaker and dialogue:
                xml_output.append(f'        <speaker>{current_speaker}</speaker>\n')
                xml_output.append(f'        <dialogue>{" ".join(dialogue).strip()}</dialogue>\n')
                dialogue = []
            current_speaker = speaker
            continue

        # ---------- DIALOGUE ----------
        if current_speaker and in_scene and not is_stage_direction(line):
            clean_line = re.sub(r"\s*\([^)]+\)\s*", " ", line).strip()
            if clean_line:
                dialogue.append(clean_line)

    # ---------- FINAL FLUSH ----------
    if in_scene:
        if current_speaker and dialogue:
            xml_output.append(f'        <speaker>{current_speaker}</speaker>\n')
            xml_output.append(f'        <dialogue>{" ".join(dialogue).strip()}</dialogue>\n')
        xml_output.append("    </scene>\n")

    xml_output.append("</script>")
    return "".join(xml_output)


def save_xml(xml_content, filename="forrest_gump_dialogue.xml"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(xml_content)
    print(f"XML saved to {filename}")

def main():
    html_content = fetch_script(url)
    xml_content = parse_dialogue(html_content)
    save_xml(xml_content)

if __name__ == "__main__":
    main()