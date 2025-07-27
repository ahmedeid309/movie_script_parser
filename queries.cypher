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

// Character Speaking Counts: Most active speakers (outgoing interactions)
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS SpeakingParts 
ORDER BY SpeakingParts DESC;

// Top 5 Most Active Speakers
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS SpeakingParts 
ORDER BY SpeakingParts DESC 
LIMIT 5;

// Most Frequent Character Pairs
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
RETURN c1.id AS From, c2.id AS To, COUNT(r) AS InteractionCount 
ORDER BY InteractionCount DESC;

// Character Participation Analysis: Speaking vs Listening
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS speaking 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, speaking, COUNT(r2) AS listening 
RETURN c.id AS Character, speaking AS SpeakingParts, listening AS ListeningParts, speaking + listening AS TotalParticipations 
ORDER BY TotalParticipations DESC;

// Characters with Most Speaking Parts
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(r) AS SpeakingParts 
ORDER BY SpeakingParts DESC;

// Characters with Most Listening Parts
MATCH ()-[r:INTERACTS]->(c:Character) 
RETURN c.id AS Character, COUNT(r) AS ListeningParts 
ORDER BY ListeningParts DESC;

// Self-Interactions (Monologues)
MATCH (c:Character)-[r:INTERACTS]->(c:Character) 
RETURN c.id AS Character, COUNT(r) AS MonologueCount;

// Speaking Parts per Scene
MATCH ()-[r:INTERACTS]->() 
RETURN r.scene AS Scene, COUNT(r) AS SpeakingPartsInScene 
ORDER BY r.scene;

// Most Active Scenes by Speaking Parts (Top 10)
MATCH ()-[r:INTERACTS]->() 
RETURN r.scene AS Scene, COUNT(r) AS SpeakingPartsInScene 
ORDER BY SpeakingPartsInScene DESC 
LIMIT 10;

// Unique Characters per Scene
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) 
WHERE c1.id <> c2.id 
RETURN r.scene AS Scene, COUNT(DISTINCT c1.id) + COUNT(DISTINCT c2.id) AS UniqueCharactersInScene 
ORDER BY r.scene;

// Character Speaking Centrality (Outgoing Connections)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS speakingDegree 
RETURN c.id AS Character, speakingDegree 
ORDER BY speakingDegree DESC;

// Character Participation Analysis (Duplicate of above for clarity)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS speaking 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, speaking, COUNT(r2) AS listening 
RETURN c.id AS Character, speaking AS SpeakingParts, listening AS ListeningParts, speaking + listening AS TotalParticipations 
ORDER BY TotalParticipations DESC;

// Summary Statistics
MATCH (c:Character) 
WITH COUNT(c) AS totalCharacters 
MATCH ()-[r:INTERACTS]->() 
RETURN totalCharacters AS TotalCharacters, COUNT(r) AS TotalSpeakingParts;

// Character Distribution by Scene
MATCH (c:Character)-[r:INTERACTS]->() 
RETURN c.id AS Character, COUNT(DISTINCT r.scene) AS ScenesAppeared 
ORDER BY ScenesAppeared DESC;

// ========================================
// LAFGRAF-STYLE ANALYSIS QUERIES
// These queries match the LaFGraF analysis method (counting participations)
// ========================================

// Character Total Participations (LaFGraF Style)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS speaking 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, speaking, COUNT(r2) AS listening 
RETURN c.id AS Character, speaking AS SpeakingParts, listening AS ListeningParts, speaking + listening AS TotalParticipations 
ORDER BY TotalParticipations DESC;

// Top 5 Characters by Total Participations (LaFGraF Style)
MATCH (c:Character)-[r:INTERACTS]->() 
WITH c, COUNT(r) AS speaking 
MATCH ()-[r2:INTERACTS]->(c) 
WITH c, speaking, COUNT(r2) AS listening 
RETURN c.id AS Character, speaking AS SpeakingParts, listening AS ListeningParts, speaking + listening AS TotalParticipations 
ORDER BY TotalParticipations DESC 
LIMIT 5;
