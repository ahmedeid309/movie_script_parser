import xml.etree.ElementTree as ET

# Load dialogue XML
tree = ET.parse("forrest_gump_dialogue.xml")
root = tree.getroot()

interactions = []
for scene in root.findall(".//scene"):
    scene_id = scene.get("id")
    speakers = scene.findall("speaker")
    for i in range(len(speakers)-1):
        from_speaker = speakers[i].text
        to_speaker = speakers[i+1].text
        interactions.append((from_speaker, to_speaker, scene_id))

# Write interactions XML
xml = ['<?xml version="1.0" encoding="UTF-8"?>\n<interactions>\n']
for from_s, to_s, scene_id in interactions[:20]:  # Limit to ~20
    xml.append(f'  <interaction from="{from_s}" to="{to_s}" scene="{scene_id}"/>\n')
xml.append('</interactions>')
with open("interactions.xml", "w", encoding="utf-8") as f:
    f.write("".join(xml))