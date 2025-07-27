CALL apoc.load.json("file:///import/interactions.json") YIELD value
UNWIND value.nodes AS node
MERGE (c:Character {id: node.id});

CALL apoc.load.json("file:///import/interactions.json") YIELD value
UNWIND value.edges AS edge
MATCH (from:Character {id: edge.from}), (to:Character {id: edge.to})
MERGE (from)-[:INTERACTS {scene: edge.scene}]->(to);
