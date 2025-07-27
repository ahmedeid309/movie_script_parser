"""
Script parsing and XML generation for the Movie Interaction Graph application.

This module handles:
- Fetching scripts from IMSDb
- Parsing HTML scripts into structured dialogue
- Generating XML output
- Extracting character interactions
"""

import requests
import re
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from config import USER_AGENT, MAX_SCENES_DEFAULT


def fetch_script(url):
    """
    Fetch a movie script from the given URL.
    
    Args:
        url (str): URL of the IMSDb script page
        
    Returns:
        str: HTML content of the script page, or None if failed
    """
    try:
        headers = {"User-Agent": USER_AGENT}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Failed to fetch script from {url}: {e}")
        return None


def is_stage_direction(line: str) -> bool:
    """
    Determine if a line is a stage direction.
    
    Args:
        line (str): Line to check
        
    Returns:
        bool: True if the line is a stage direction
    """
    line = line.strip()
    return (
        line.startswith("(")
        or line.endswith(")")
        or "EXT." in line or "INT." in line
        or re.match(r"^[A-Z0-9 .]+:$", line)
        or re.match(r"^[A-Z ]+\.$", line)
    )


def parse_dialogue(html, max_scenes=MAX_SCENES_DEFAULT):
    """
    Parse HTML script content into structured dialogue XML.
    
    Args:
        html (str): HTML content of the script page
        max_scenes (int): Maximum number of scenes to parse
        
    Returns:
        str: XML string containing structured dialogue, or None if failed
    """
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
            
        # Check for scene headers (EXT./INT.)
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
            
        # Check for speaker lines
        speaker_match = re.match(
            r"""^\s*([A-Z0-9#&' .]+?)\s*(?:\([^)]+\))?:?\s*$""",
            line,
            re.VERBOSE,
        )
        
        if in_scene and speaker_match:
            current_speaker = speaker_match.group(1).strip().title()
            expecting_dialogue = True
            continue
            
        # Process dialogue lines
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
    
    # Close the last scene
    if in_scene:
        xml.append("    </scene>\n")
    
    xml.append("</script>")
    return "".join(xml)


def extract_interactions_from_xml(xml_str):
    """
    Extract character interactions from XML dialogue.
    
    Args:
        xml_str (str): XML string containing dialogue
        
    Returns:
        list: List of interaction dictionaries with 'from', 'to', and 'scene' keys
    """
    try:
        root = ET.fromstring(xml_str)
        interactions = []
        
        for scene in root.findall(".//scene"):
            scene_id = scene.get("id")
            speakers = scene.findall("speaker")
            
            # Create interactions between consecutive speakers
            for i in range(len(speakers) - 1):
                from_speaker = speakers[i].text
                to_speaker = speakers[i + 1].text
                
                interactions.append({
                    "from": from_speaker,
                    "to": to_speaker,
                    "scene": int(scene_id)
                })
        
        return interactions
    except ET.ParseError as e:
        print(f"XML parsing error: {e}")
        return []


def create_interactions_xml(interactions):
    """
    Create simple interactions XML format.
    
    Args:
        interactions (list): List of interaction dictionaries
        
    Returns:
        str: XML string in simple interactions format
    """
    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<interactions>']
    
    for interaction in interactions:
        xml_lines.append(
            f'  <interaction from="{interaction["from"]}" '
            f'to="{interaction["to"]}" scene="{interaction["scene"]}"/>'
        )
    
    xml_lines.append('</interactions>')
    return '\n'.join(xml_lines)


def process_script_url(url, max_scenes=MAX_SCENES_DEFAULT):
    """
    Complete script processing pipeline from URL to interactions.
    
    Args:
        url (str): URL of the IMSDb script page
        max_scenes (int): Maximum number of scenes to parse
        
    Returns:
        tuple: (dialogue_xml, interactions_xml, interactions_list, success_message) or (None, None, None, error_message)
    """
    # Fetch the script
    html = fetch_script(url)
    if not html:
        return None, None, None, "Failed to fetch script from the provided URL."
    
    # Parse into dialogue XML
    dialogue_xml = parse_dialogue(html, max_scenes)
    if not dialogue_xml:
        return None, None, None, "Failed to parse script. Is it a valid IMSDb script page?"
    
    # Extract interactions
    interactions = extract_interactions_from_xml(dialogue_xml)
    if not interactions:
        return dialogue_xml, None, [], "Script parsed successfully but no character interactions found."
    
    # Create simple interactions XML
    interactions_xml = create_interactions_xml(interactions)
    
    return dialogue_xml, interactions_xml, interactions, "Script processed successfully." 