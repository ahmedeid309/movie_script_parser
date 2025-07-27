"""
HTML templates for the Movie Interaction Graph application.

This module contains all HTML templates used by the Flask application,
including the main page, interactions analysis page, and styling.
"""

from config import GRAPH_LAYOUT, GRAPH_ROWS, GRAPH_PADDING, GRAPH_HEIGHT


# Main page template
MAIN_PAGE_TEMPLATE = '''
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
      height: ''' + GRAPH_HEIGHT + ''';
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
              <a class="download-link" href="/download_xml">Download Dialogue XML</a>
              <a class="download-link" href="/download_interactions_xml" style="margin-left: 10px;">Download Interactions XML</a>
              <a class="download-link" href="/download_json" style="margin-left: 10px;">Download JSON</a>
                  <a class="download-link" href="/interactions" style="margin-left: 10px;">Go to Interactions Analysis</a>
            <a class="download-link" href="/lafgraf" style="margin-left: 10px;">View LAF/GrAF Format</a>
    {% endif %}
    {% if show_graph %}
    <div class="graph-section">
      <h2 style="margin-top:0;font-size:1.3rem;color:#1565c0;font-weight:600;">Character Interaction Graph</h2>
      <div id="cy"></div>
    </div>
    {% endif %}
    
    <script src="https://unpkg.com/cytoscape/dist/cytoscape.min.js"></script>
    <script>
    let cy; // Global variable for cytoscape instance
    
    {% if show_graph %}
    fetch('/graph_data')
      .then(res => res.json())
      .then(data => {
        cy = cytoscape({
          container: document.getElementById('cy'),
          elements: [...data.nodes, ...data.edges],
          style: [
            { selector: 'node', style: { 'label': 'data(id)', 'background-color': '#2980b9', 'color': '#fff', 'text-valign': 'center', 'text-halign': 'center', 'font-size': '18px', 'text-outline-width': 2, 'text-outline-color': '#2980b9' } },
            { selector: 'edge', style: { 'label': 'data(scene)', 'width': 2, 'line-color': '#6dd5fa', 'target-arrow-color': '#6dd5fa', 'target-arrow-shape': 'triangle', 'font-size': '14px', 'curve-style': 'bezier' } },
            { selector: 'edge:selected', style: { 'line-color': '#e74c3c', 'width': 16, 'z-index': 9999, 'target-arrow-color': '#e74c3c', 'opacity': 0.7, 'font-size': '24px', 'text-outline-width': 3, 'text-outline-color': '#fff', 'text-background-color': '#fff', 'text-background-opacity': 0.9, 'text-background-padding': '6px', 'text-rotation': 'autorotate', 'text-margin-y': '-10px' } },
            { selector: 'edge:selected text', style: { 'z-index': 10000, 'text-background-color': '#fff', 'text-background-opacity': 1, 'text-background-padding': '8px', 'font-size': '26px', 'font-weight': 'bold' } }
          ],
          layout: {
            name: 'grid',
            rows: 3,
            padding: 20
          }
        });

      });
    {% endif %}
    </script>
  </div>
  <footer>
    &copy; 2025 Movie Interaction Graph &middot; Visualization powered by Neo4j & Cytoscape.js
  </footer>
</body>
</html>
'''


# Interactions analysis page template
INTERACTIONS_PAGE_TEMPLATE = '''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Character Interactions Analysis</title>
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap" rel="stylesheet">
  <style>
    body {
      background: #f4f6fb;
      font-family: 'Roboto', Arial, sans-serif;
      margin: 0;
      padding: 0;
    }
    .container {
      max-width: 1200px;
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
    .back-link {
      display: inline-block;
      margin-bottom: 24px;
      padding: 8px 18px;
      background: #f1f8ff;
      color: #1565c0;
      border-radius: 6px;
      text-decoration: none;
      font-weight: 500;
      border: 1px solid #b3d1f7;
      transition: background 0.2s, color 0.2s;
    }
    .back-link:hover {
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
      height: ''' + GRAPH_HEIGHT + ''';
      border-radius: 8px;
      background: #fff;
      border: 1.5px solid #e3eaf2;
    }
    .query-section {
      margin-top: 32px;
      background: #f8fafc;
      border-radius: 12px;
      box-shadow: 0 2px 8px rgba(41,128,185,0.06);
      padding: 18px;
    }
    .query-section h2 {
      margin-top: 0;
      font-size: 1.3rem;
      color: #1565c0;
      font-weight: 600;
    }
    .query-section p {
      color: #6c7a89;
      margin-bottom: 16px;
    }
    select, textarea, button {
      padding: 8px 12px;
      border: 1px solid #d1d8e0;
      border-radius: 6px;
      font-size: 14px;
    }
    select {
      background: #fff;
      min-width: 200px;
    }
    textarea {
      width: 100%;
      height: 80px;
      font-family: monospace;
      resize: vertical;
      margin-bottom: 12px;
    }
    button {
      background: #2980b9;
      color: #fff;
      border: none;
      cursor: pointer;
      margin-right: 8px;
    }
    button:hover {
      background: #2574a9;
    }
    .execute-btn {
      background: linear-gradient(90deg, #27ae60 0%, #2ecc71 100%);
      font-weight: 600;
      padding: 10px 20px;
    }
    .execute-btn:hover {
      background: linear-gradient(90deg, #229954 0%, #27ae60 100%);
    }
    .results-section {
      background: #fff;
      border: 1px solid #d1d8e0;
      border-radius: 6px;
      padding: 16px;
      min-height: 100px;
      max-height: 400px;
      overflow-y: auto;
      display: none;
    }
    .error-message {
      background: #fdecea;
      color: #c0392b;
      padding: 10px;
      border-radius: 6px;
      margin-bottom: 16px;
      border-left: 4px solid #e74c3c;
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
    <a href="/" class="back-link">← Back to Script Loading</a>
    <h1>Character Interactions Analysis</h1>
    <div class="subtitle">Analyze character interactions and relationships from your loaded movie script.</div>
    
    {% if not neo4j_available %}
    <div class="error-message">
      <strong>Neo4j Database Not Available</strong><br>
      Please go back to the main page and load a movie script first.
    </div>
    {% else %}
    
    <div class="graph-section">
      <h2>Character Interaction Graph</h2>
      <div id="cy"></div>
    </div>
    
    <div class="query-section">
      <h2>Graph Visualization Queries</h2>
      <p>Execute queries to modify the graph visualization. These queries should return nodes and relationships for the graph.</p>
      
      <div style="display: flex; gap: 12px; margin-bottom: 16px;">
        <select id="graphQuerySelect">
          <option value="">Select a predefined graph query...</option>
          <option value="MATCH (c:Character) RETURN c">Show all characters</option>
          <option value="MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1, r, c2">Show all interactions</option>
        </select>
        <button onclick="loadGraphQuery()">Load Query</button>
      </div>
      
      <textarea id="graphQueryInput" placeholder="Enter your graph Cypher query here..."></textarea>
      
      <div style="margin-bottom: 16px;">
        <button onclick="executeGraphQuery()" class="execute-btn">Update Graph</button>
        <button onclick="resetGraph()">Reset Graph</button>
      </div>
    </div>
    
    <div class="query-section">
      <h2>Table Analysis Queries</h2>
      <p>Execute queries to analyze data in table format. These queries should return structured data for analysis.</p>
      
      <div style="display: flex; gap: 12px; margin-bottom: 16px;">
        <select id="tableQuerySelect">
          <option value="">Select a predefined table query...</option>
          <option value="MATCH (c:Character) RETURN c.id AS Character ORDER BY c.id">List all characters</option>
          <option value="MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene ORDER BY r.scene">All interactions by scene</option>
          <option value="MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS SpeakingParts ORDER BY SpeakingParts DESC">Characters by speaking parts</option>
          <option value="MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS SpeakingParts ORDER BY SpeakingParts DESC LIMIT 5">Top 5 most active speakers</option>
          <option value="MATCH ()-[r:INTERACTS]->() RETURN r.scene AS Scene, COUNT(r) AS SpeakingPartsInScene ORDER BY SpeakingPartsInScene DESC LIMIT 10">Top 10 most active scenes</option>
          <option value="MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, COUNT(r) AS InteractionCount ORDER BY InteractionCount DESC">Most frequent character pairs</option>
          <option value="MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS SpeakingParts ORDER BY SpeakingParts DESC">Characters with most speaking parts</option>
          <option value="MATCH ()-[r:INTERACTS]->(c:Character) RETURN c.id AS Character, COUNT(r) AS ListeningParts ORDER BY ListeningParts DESC">Characters with most listening parts</option>
          <option value="MATCH ()-[r:INTERACTS]->() RETURN r.scene AS Scene, COUNT(r) AS SpeakingPartsInScene ORDER BY r.scene">Speaking parts per scene</option>
          <option value="MATCH (c:Character)-[r:INTERACTS]->() WITH c, COUNT(r) AS speaking MATCH ()-[r2:INTERACTS]->(c) WITH c, speaking, COUNT(r2) AS listening RETURN c.id AS Character, speaking AS SpeakingParts, listening AS ListeningParts, speaking + listening AS TotalParticipations ORDER BY TotalParticipations DESC LIMIT 5">Top 5 by total participations (LaFGraF style)</option>
        </select>
        <button onclick="loadTableQuery()">Load Query</button>
      </div>
      
      <textarea id="tableQueryInput" placeholder="Enter your table Cypher query here..."></textarea>
      
      <div style="margin-bottom: 16px;">
        <button onclick="executeTableQuery()" class="execute-btn">Execute Query</button>
        <button onclick="clearTableResults()">Clear Results</button>
      </div>
      
      <div id="tableQueryResults" class="results-section">
        <div id="tableResultsContent"></div>
      </div>
    </div>
    
    <script src="https://unpkg.com/cytoscape/dist/cytoscape.min.js"></script>
    <script>
    let cy;
    
    // Initialize graph
    fetch('/graph_data')
      .then(res => res.json())
      .then(data => {
        cy = cytoscape({
          container: document.getElementById('cy'),
          elements: [...data.nodes, ...data.edges],
          style: [
            { selector: 'node', style: { 'label': 'data(id)', 'background-color': '#2980b9', 'color': '#fff', 'text-valign': 'center', 'text-halign': 'center', 'font-size': '18px', 'text-outline-width': 2, 'text-outline-color': '#2980b9' } },
            { selector: 'edge', style: { 'label': 'data(scene)', 'width': 2, 'line-color': '#6dd5fa', 'target-arrow-color': '#6dd5fa', 'target-arrow-shape': 'triangle', 'font-size': '14px', 'curve-style': 'bezier' } },
            { selector: 'edge:selected', style: { 'line-color': '#e74c3c', 'width': 16, 'z-index': 9999, 'target-arrow-color': '#e74c3c', 'opacity': 0.7, 'font-size': '24px', 'text-outline-width': 3, 'text-outline-color': '#fff', 'text-background-color': '#fff', 'text-background-opacity': 0.9, 'text-background-padding': '6px', 'text-rotation': 'autorotate', 'text-margin-y': '-10px' } },
            { selector: 'edge:selected text', style: { 'z-index': 10000, 'text-background-color': '#fff', 'text-background-opacity': 1, 'text-background-padding': '8px', 'font-size': '26px', 'font-weight': 'bold' } }
          ],
          layout: {
            name: 'grid',
            rows: 3,
            padding: 20
          }
        });
      });
      
    // Graph Query Functions
    function loadGraphQuery() {
      const select = document.getElementById('graphQuerySelect');
      const textarea = document.getElementById('graphQueryInput');
      if (select.value) {
        textarea.value = select.value;
      }
    }
    
    function executeGraphQuery() {
      const query = document.getElementById('graphQueryInput').value.trim();
      if (!query) {
        alert('Please enter a graph query');
        return;
      }
      
      if (!cy) {
        alert('Graph is not available');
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
        console.log('Graph query results:', data.results);
        if (data.error) {
          alert(`Graph query error: ${data.error}`);
        } else {
          updateGraphWithQueryResults(data.results);
        }
      })
      .catch(error => {
        alert(`Graph query error: ${error.message}`);
      });
    }
    
    function updateGraphWithQueryResults(results) {
      if (!cy) {
        alert('Graph is not available');
        return;
      }
      
      const nodes = [];
      const edges = [];
      
      results.forEach(record => {
        if (record.c) {
          let characterId = null;
          if (typeof record.c === 'object' && record.c.id) {
            characterId = record.c.id;
          } else if (typeof record.c === 'string') {
            const match = record.c.match(/properties=\{'id': '([^']+)'\}/);
            if (match) {
              characterId = match[1];
            }
          }
          if (characterId) {
            nodes.push({ data: { id: characterId } });
          }
        } else if (record.source && record.target && record.scene) {
          nodes.push({ data: { id: record.source } });
          nodes.push({ data: { id: record.target } });
          edges.push({ 
            data: { 
              source: record.source, 
              target: record.target, 
              scene: record.scene 
            } 
          });
        } else if (record.c1 && record.c2 && record.r) {
          let c1Id = null, c2Id = null, scene = 1;
          
          if (typeof record.c1 === 'object' && record.c1.id) {
            c1Id = record.c1.id;
          } else if (typeof record.c1 === 'string') {
            const match = record.c1.match(/properties=\{'id': '([^']+)'\}/);
            if (match) c1Id = match[1];
          }
          
          if (typeof record.c2 === 'object' && record.c2.id) {
            c2Id = record.c2.id;
          } else if (typeof record.c2 === 'string') {
            const match = record.c2.match(/properties=\{'id': '([^']+)'\}/);
            if (match) c2Id = match[1];
          }
          
          if (typeof record.r === 'object' && record.r.scene) {
            scene = record.r.scene;
          } else if (typeof record.r === 'string') {
            const match = record.r.match(/properties=\{'scene': (\d+)\}/);
            if (match) scene = parseInt(match[1]);
          }
          
          if (c1Id) nodes.push({ data: { id: c1Id } });
          if (c2Id) nodes.push({ data: { id: c2Id } });
          if (c1Id && c2Id) {
            edges.push({ 
              data: { 
                source: c1Id, 
                target: c2Id, 
                scene: scene 
              } 
            });
          }
        }
      });
      
      const uniqueNodes = nodes.filter((node, index, self) => 
        index === self.findIndex(n => n.data.id === node.data.id)
      );
      
      const validEdges = edges.filter(edge => {
        const sourceExists = uniqueNodes.some(node => node.data.id === edge.data.source);
        const targetExists = uniqueNodes.some(node => node.data.id === edge.data.target);
        return sourceExists && targetExists;
      });
      
      cy.elements().remove();
      cy.add([...uniqueNodes, ...validEdges]);
      cy.layout({ name: 'grid', rows: 3, padding: 20 }).run();
    }
    
    function resetGraph() {
      if (!cy) {
        alert('Graph is not available');
        return;
      }
      
      fetch('/graph_data')
        .then(res => res.json())
        .then(data => {
          cy.elements().remove();
          cy.add([...data.nodes, ...data.edges]);
          cy.layout({ name: 'grid', rows: 3, padding: 20 }).run();
        });
    }
    
    // Table Query Functions
    function loadTableQuery() {
      const select = document.getElementById('tableQuerySelect');
      const textarea = document.getElementById('tableQueryInput');
      if (select.value) {
        textarea.value = select.value;
      }
    }
    
    function executeTableQuery() {
      const query = document.getElementById('tableQueryInput').value.trim();
      if (!query) {
        alert('Please enter a table query');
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
        const resultsDiv = document.getElementById('tableQueryResults');
        const contentDiv = document.getElementById('tableResultsContent');
        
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
        const resultsDiv = document.getElementById('tableQueryResults');
        const contentDiv = document.getElementById('tableResultsContent');
        contentDiv.innerHTML = `<div style="color: #e74c3c; font-weight: 600;">Error: ${error.message}</div>`;
        resultsDiv.style.display = 'block';
      });
    }
    
    function clearTableResults() {
      document.getElementById('tableQueryInput').value = '';
      document.getElementById('tableQueryResults').style.display = 'none';
      document.getElementById('tableResultsContent').innerHTML = '';
    }
    </script>
    {% endif %}
  </div>
  <footer>
    &copy; 2025 Movie Interaction Graph &middot; Visualization powered by Neo4j & Cytoscape.js
  </footer>
</body>
</html>
'''


# LAF/GrAF page template
LAFGRAF_PAGE_TEMPLATE = '''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LAF/GrAF Character Interactions</title>
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap" rel="stylesheet">
  <style>
    body {
      background: #f4f6fb;
      font-family: 'Roboto', Arial, sans-serif;
      margin: 0;
      padding: 0;
    }
    .container {
      max-width: 1200px;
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
    .back-link {
      display: inline-block;
      margin-bottom: 24px;
      padding: 8px 18px;
      background: #f1f8ff;
      color: #1565c0;
      border-radius: 6px;
      text-decoration: none;
      font-weight: 500;
      border: 1px solid #b3d1f7;
      transition: background 0.2s, color 0.2s;
    }
    .back-link:hover {
      background: #d0e6fa;
      color: #0d47a1;
    }
    .info-section {
      background: #f8fafc;
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }
    .info-section h2 {
      margin-top: 0;
      font-size: 1.3rem;
      color: #1565c0;
      font-weight: 600;
    }
    .info-section p {
      color: #6c7a89;
      line-height: 1.6;
      margin-bottom: 12px;
    }
    .xml-section {
      background: #f8fafc;
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }
    .xml-section h2 {
      margin-top: 0;
      font-size: 1.3rem;
      color: #1565c0;
      font-weight: 600;
    }
    .xml-content {
      background: #fff;
      border: 1px solid #d1d8e0;
      border-radius: 6px;
      padding: 16px;
      font-family: 'Courier New', monospace;
      font-size: 12px;
      line-height: 1.4;
      max-height: 400px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-wrap: break-word;
    }
    .download-btn {
      display: inline-block;
      background: linear-gradient(90deg, #27ae60 0%, #2ecc71 100%);
      color: #fff;
      border: none;
      border-radius: 6px;
      padding: 12px 24px;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      margin-right: 12px;
      transition: background 0.2s;
    }
    .download-btn:hover {
      background: linear-gradient(90deg, #229954 0%, #27ae60 100%);
    }
    .error-message {
      background: #fdecea;
      color: #c0392b;
      padding: 15px;
      border-radius: 6px;
      margin-bottom: 16px;
      border-left: 4px solid #e74c3c;
    }
    .success-message {
      background: #eafaf1;
      color: #218c5a;
      padding: 15px;
      border-radius: 6px;
      margin-bottom: 16px;
      border-left: 4px solid #27ae60;
    }
    .summary-section {
      margin: 30px 0;
    }
    .summary-section h2 {
      color: #2c3e50;
      margin-bottom: 20px;
      font-size: 1.5rem;
      border-bottom: 2px solid #3498db;
      padding-bottom: 10px;
    }
    .summary-content {
      background: #f8f9fa;
      border: 1px solid #e9ecef;
      border-radius: 8px;
      padding: 30px;
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      line-height: 1.8;
      font-size: 14px;
      color: #333;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .summary-content strong {
      color: #2c3e50;
      font-weight: 600;
    }
    .summary-content h3 {
      color: #2c3e50;
      font-size: 1.4rem;
      font-weight: 700;
      margin: 20px 0 15px 0;
      border-bottom: 2px solid #3498db;
      padding-bottom: 8px;
    }
    .summary-content h4 {
      color: #34495e;
      font-size: 1.1rem;
      font-weight: 600;
      margin: 15px 0 10px 0;
      border-left: 3px solid #3498db;
      padding-left: 10px;
    }
    .summary-content ul, .summary-content ol {
      margin: 10px 0 15px 20px;
      padding-left: 20px;
    }
    .summary-content li {
      margin: 8px 0;
      line-height: 1.6;
    }
    .summary-content ul li {
      list-style-type: disc;
      color: #2c3e50;
    }
    .summary-content ol li {
      list-style-type: decimal;
      color: #2c3e50;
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
    <a href="/" class="back-link">← Back to Script Loading</a>
                <h1>Character Analysis Summary</h1>
            <div class="subtitle">Comprehensive analysis of character interactions, relationships, and story patterns.</div>
    
                <div class="info-section">
              <h2>About Character Analysis Summary</h2>
              <p>This analysis provides a comprehensive <strong>summary report</strong> of character interactions and patterns from the movie script.</p>
              <p>The summary includes:</p>
              <ul>
                <li><strong>Overall Statistics:</strong> Total characters, interactions, and scenes</li>
                <li><strong>Character Importance:</strong> Main, supporting, and minor characters</li>
                <li><strong>Most Active Characters:</strong> Top 5 characters by interaction count</li>
                <li><strong>Interaction Types:</strong> Breakdown of dialogues vs monologues</li>
                <li><strong>Most Active Scenes:</strong> Scenes with highest interaction density</li>
                <li><strong>Character Relationships:</strong> Most frequent character pairs</li>
                <li><strong>Role Analysis:</strong> Speaking patterns and character centrality</li>
                <li><strong>Key Insights:</strong> Most important patterns and relationships</li>
              </ul>
              <p>This summary provides clear, actionable insights into the character dynamics and story structure.</p>
            </div>
    
    {% if not neo4j_available %}
    <div class="error-message">
      <strong>Neo4j Database Not Available</strong><br>
      Please go back to the main page and load a movie script first to generate LAF/GrAF data.
    </div>
    {% else %}
    
    {% if lafgraf_message %}
    <div class="summary-section">
      <h2>Analysis Results</h2>
      <div class="summary-content">{{ lafgraf_message | safe }}</div>
    </div>
    {% endif %}
    
    {% if lafgraf_xml %}
    <div class="xml-section">
      <h2>Generated LAF/GrAF XML</h2>
      <div class="xml-content">{{ lafgraf_xml }}</div>
      <div style="margin-top: 16px;">
        <a href="/download_lafgraf" class="download-btn">Download LAF/GrAF XML</a>
      </div>
    </div>
    {% else %}
    <div class="error-message">
      <strong>No LAF/GrAF Data Available</strong><br>
      Please load a movie script first to generate character interaction data.
    </div>
    {% endif %}
    
    {% endif %}
  </div>
  <footer>
         &copy; 2025 Movie Interaction Graph &middot; Character Analysis Summary
  </footer>
</body>
</html>
''' 