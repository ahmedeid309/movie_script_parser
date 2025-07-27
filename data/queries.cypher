// Movie Interaction Graph - Cypher Queries
// Universal queries that work with any movie script

// ========================================
// GRAPH VISUALIZATION QUERIES
// Use these queries for interactive graph visualization
// ========================================

// Basic Graph: All characters and interactions
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
RETURN c1, r, c2;

// All Characters
MATCH (c:Character) 
RETURN c;

// Most Connected Characters (Graph View)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS connections 
WHERE connections > 5
RETURN c, connections;

// Character Interaction Pairs
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
WHERE c1.id <> c2.id
RETURN c1, r, c2;

// ========================================
// TABLE ANALYSIS QUERIES
// Use these queries for detailed data analysis in table format
// ========================================

// Character List: All characters alphabetically
MATCH (c:Character) 
RETURN c.id AS Character 
ORDER BY c.id;

// Interaction Details: All interactions by scene
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
RETURN c1.id AS From, c2.id AS To, r.scene AS Scene 
ORDER BY r.scene;

// Character Interaction Partners: Who interacts with whom
MATCH (c:Character)-[r:INTERACTS]->(other) 
RETURN c.id AS Character, other.id AS InteractedWith, r.scene AS Scene 
ORDER BY c.id, r.scene;

// Character Interaction Counts: Most active characters
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS Interactions 
ORDER BY Interactions DESC;

// Top 5 Most Interactive Characters
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS Interactions 
ORDER BY Interactions DESC 
LIMIT 5;

// Most Frequent Character Pairs
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
RETURN c1.id AS From, c2.id AS To, COUNT(r) AS InteractionCount 
ORDER BY InteractionCount DESC;

// Outgoing vs Incoming Interactions
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS outgoing 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, outgoing, COUNT(r2) AS incoming 
RETURN c.id AS Character, outgoing AS Outgoing, incoming AS Incoming, outgoing + incoming AS TotalConnections 
ORDER BY TotalConnections DESC;

// Characters with Most Outgoing Interactions
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS OutgoingInteractions 
ORDER BY OutgoingInteractions DESC;

// Characters with Most Incoming Interactions
MATCH ()-[r:INTERACTS]->(c:Character) 
RETURN c.id AS Character, COUNT(r) AS IncomingInteractions 
ORDER BY IncomingInteractions DESC;

// Self-Interactions (Monologues)
MATCH (c:Character)-[r:INTERACTS]->(c:Character) 
RETURN c.id AS Character, COUNT(r) AS SelfInteractions;

// Interactions per Scene
MATCH ()-[r:INTERACTS]->() 
RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene 
ORDER BY r.scene;

// Most Active Scenes (Top 10)
MATCH ()-[r:INTERACTS]->() 
RETURN r.scene AS Scene, COUNT(r) AS InteractionsInScene 
ORDER BY InteractionsInScene DESC 
LIMIT 10;

// Unique Characters per Scene
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
WHERE c1.id <> c2.id 
RETURN r.scene AS Scene, COUNT(DISTINCT c1.id) + COUNT(DISTINCT c2.id) AS UniqueCharactersInScene 
ORDER BY r.scene;

// Character Degree Centrality (Total Connections)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS degree 
RETURN c.id AS Character, degree 
ORDER BY degree DESC;

// Character Connection Analysis
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS outgoing 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, outgoing, COUNT(r2) AS incoming 
RETURN c.id AS Character, outgoing AS Outgoing, incoming AS Incoming, outgoing + incoming AS TotalConnections 
ORDER BY TotalConnections DESC;

// Summary Statistics
MATCH (c:Character) 
WITH COUNT(c) AS totalCharacters 
MATCH ()-[r:INTERACTS]->() 
RETURN totalCharacters AS TotalCharacters, COUNT(r) AS TotalInteractions;

// Character Distribution by Scene
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(DISTINCT r.scene) AS ScenesAppeared 
ORDER BY ScenesAppeared DESC;
