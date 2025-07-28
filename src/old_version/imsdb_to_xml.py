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

def is_stage_direction(line: str) -> bool:
    """Return True only for obvious directions / headings."""
    line = line.strip()
    return (
        line.startswith("(")              # parenthetical
        or line.endswith(")")             # …)
        or "EXT." in line or "INT." in line
        or re.match(r"^[A-Z0-9 .]+:$", line)  # e.g., SPEAKER:
        or re.match(r"^[A-Z ]+\.$", line)  
    )

# ... imports and url stay the same ...

def parse_dialogue(html, max_scenes=15):
    """
    Parse the IMSDb screenplay and return an XML string with at most `max_scenes`
    scenes.  For every <b> SPEAKER </b> tag we keep **only the very first
    non-blank, non-direction line that follows it** – so action lines like
    “He opens a box of chocolates …” are automatically skipped.
    """
    soup = BeautifulSoup(html, "html.parser")
    pre = soup.find("pre")
    if pre is None:
        sys.exit("Error: no <pre> tag found in page.")

    xml = ["<script>\n"]
    scene_id = 1
    in_scene = False
    current_speaker = None
    expecting_dialogue = False          # True right after we’ve read a speaker

    # Work line-by-line inside the <pre> tag
    for raw in pre.get_text().splitlines():
        line = raw.strip()
        if not line:
            continue

        # ── 1.  Scene heading ────────────────────────────────────────────────
        if line.startswith(("EXT.", "INT.")):
            if scene_id > max_scenes:          # we’re finished
                break

            if in_scene:
                xml.append("    </scene>\n")   # close previous scene

            xml.append(f'    <scene id="{scene_id}">\n')
            scene_id += 1
            in_scene = True
            current_speaker = None
            expecting_dialogue = False
            continue

        # ── 2.  Speaker line (<b> tags appear in the text as all-caps names) ─
        speaker_match = re.match(
            r"""^\s*                # indent
                ([A-Z0-9#&' .]+?)   # name
                \s*                 # spaces
                (?:\([^)]+\))?      # optional (V.O.) etc.
                :?                  # optional colon
                \s*$                # end
            """,
            line,
            re.VERBOSE,
        )

        if in_scene and speaker_match:
            current_speaker = speaker_match.group(1).strip().title()
            expecting_dialogue = True           # next suitable line is dialogue
            continue

        # ── 3.  Dialogue line (first non-direction line after a speaker) ─────
        if expecting_dialogue and current_speaker and in_scene:
            if is_stage_direction(line):        # skip action / directions
                continue

            clean = re.sub(r"\s*\([^)]+\)\s*", " ", line).strip()
            if clean:
                xml.append(f'        <speaker>{current_speaker}</speaker>\n')
                xml.append(f'        <dialogue>{clean}</dialogue>\n')
            expecting_dialogue = False          # we got the line
            current_speaker = None
            continue
        # Any other lines are ignored (stage directions, scene numbers, etc.)

    # ── 4.  Close the final scene & wrap-up ──────────────────────────────────
    if in_scene:
        xml.append("    </scene>\n")
    xml.append("</script>")
    return "".join(xml)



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