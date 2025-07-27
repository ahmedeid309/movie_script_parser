// Universal Movie Script Queries (Works with any movie)

// Graph View Examples
MATCH (c:Character) RETURN c; // Returns all characters
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1, r, c2; // Displays all interactions
MATCH (c:Character)-[r:INTERACTS]->(other) RETURN c, r, other; // Shows all character interactions
MATCH ()-[r:INTERACTS]->() RETURN r; // Lists all relationship details

// Table View Examples
MATCH (c:Character) RETURN c.id AS Character ORDER BY c.id; // Lists all character IDs alphabetically
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene ORDER BY r.scene; // Details interactions by scene
MATCH (c:Character)-[r:INTERACTS]->(other) RETURN c.id AS Character, other.id AS InteractedWith, r.scene AS Scene ORDER BY c.id, r.scene; // All character interaction partners
MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC; // Characters ranked by interaction count
MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC LIMIT 5; // Top 5 most interactive characters

// Advanced Analysis Queries
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, COUNT(r) AS InteractionCount ORDER BY InteractionCount DESC; // Most frequent interactions
MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS OutgoingInteractions ORDER BY OutgoingInteractions DESC; // Characters with most outgoing interactions
MATCH ()-[r:INTERACTS]->(c:Character) RETURN c.id AS Character, COUNT(r) AS IncomingInteractions ORDER BY IncomingInteractions DESC; // Characters with most incoming interactions
MATCH (c:Character)-[r:INTERACTS]->(c:Character) RETURN c.id AS Character, COUNT(r) AS SelfInteractions; // Characters talking to themselves (if any)

// Scene Analysis
MATCH ()-[r:INTERACTS]->() RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene ORDER BY r.scene; // Interactions per scene
MATCH ()-[r:INTERACTS]->() RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene ORDER BY InteractionsInScene DESC LIMIT 10; // Top 10 most active scenes
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) WHERE c1.id <> c2.id RETURN r.scene AS Scene, COUNT(DISTINCT c1.id) + COUNT(DISTINCT c2.id) AS UniqueCharactersInScene ORDER BY r.scene; // Unique characters per scene

// Character Network Analysis
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS degree 
RETURN c.id AS Character, degree 
ORDER BY degree DESC; // Character degree centrality (total connections)

MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS outgoing 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, outgoing, COUNT(r2) AS incoming 
RETURN c.id AS Character, outgoing AS Outgoing, incoming AS Incoming, outgoing + incoming AS TotalConnections 
ORDER BY TotalConnections DESC; // Character connection analysis
