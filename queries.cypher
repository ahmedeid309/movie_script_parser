// Graph View Examples
MATCH (c:Character) RETURN c;
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1, r, c2;
MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN c, r, other;
MATCH ()-[r:INTERACTS]->() RETURN r;

// Table View Examples
MATCH (c:Character) RETURN c.id AS Character;
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene;
MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN other.id AS InteractedWith, r.scene AS Scene;
MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC LIMIT 1;
