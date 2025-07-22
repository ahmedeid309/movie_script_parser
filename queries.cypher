// Forrest Gump Queries

// Graph View Examples
MATCH (c:Character) RETURN c; // Returns all characters (e.g., 4 nodes: Doctor, Forrest, Mrs. Gump, Nurse)
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1, r, c2; // Displays all interactions (e.g., 6 relationships)
MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN c, r, other; // Shows Forrest's interactions
MATCH ()-[r:INTERACTS]->() RETURN r; // Lists all relationship details

// Table View Examples
MATCH (c:Character) RETURN c.id AS Character; // Lists all character IDs
MATCH (c1:Character)-[r:INTERACTS]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene; // Details interactions by scene
MATCH (c:Character {id: "Forrest"})-[r:INTERACTS]->(other) RETURN other.id AS InteractedWith, r.scene AS Scene; // Forrest's interaction partners
MATCH (c:Character)-[r:INTERACTS]->() RETURN c.id AS Character, COUNT(r) AS Interactions ORDER BY Interactions DESC LIMIT 1; // Most interactive character

// The Shawshank Redemption Queries

// Graph View Examples
MATCH (c:Character) WHERE c.movie = "The Shawshank Redemption" RETURN c; // Returns all characters for the movie
MATCH (c1:Character)-[r:INTERACTS {movie: "The Shawshank Redemption"}]->(c2:Character) RETURN c1, r, c2; // Shows interactions specific to the movie
MATCH (c:Character {id: "Andy"})-[r:INTERACTS]->(other) WHERE c.movie = "The Shawshank Redemption" RETURN c, r, other; // Andy's interactions

// Table View Examples
MATCH (c:Character) WHERE c.movie = "The Shawshank Redemption" RETURN c.id AS Character; // Lists characters by movie
MATCH (c1:Character)-[r:INTERACTS {movie: "The Shawshank Redemption"}]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene; // Interactions by scene
MATCH (c:Character {id: "Andy"})-[r:INTERACTS]->(other) WHERE c.movie = "The Shawshank Redemption" RETURN other.id AS InteractedWith, r.scene AS Scene; // Andy's partners

// The Godfather Queries

// Graph View Examples
MATCH (c:Character) WHERE c.movie = "The Godfather" RETURN c; // Returns all characters for the movie
MATCH (c1:Character)-[r:INTERACTS {movie: "The Godfather"}]->(c2:Character) RETURN c1, r, c2; // Shows interactions specific to the movie
MATCH (c:Character {id: "Michael"})-[r:INTERACTS]->(other) WHERE c.movie = "The Godfather" RETURN c, r, other; // Michael's interactions

// Table View Examples
MATCH (c:Character) WHERE c.movie = "The Godfather" RETURN c.id AS Character; // Lists characters by movie
MATCH (c1:Character)-[r:INTERACTS {movie: "The Godfather"}]->(c2:Character) RETURN c1.id AS From, c2.id AS To, r.scene AS Scene; // Interactions by scene
MATCH (c:Character {id: "Michael"})-[r:INTERACTS]->(other) WHERE c.movie = "The Godfather" RETURN other.id AS InteractedWith, r.scene AS Scene; // Michael's partners
