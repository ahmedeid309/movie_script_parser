"""
LAF/GrAF (Linguistic Annotation Framework/Graph Annotation Framework) generator.

This module handles the conversion of character interactions to LAF/GrAF XML format,
which is a standardized way to represent linguistic and graph annotations.
Includes comprehensive analysis features for character interaction patterns.
"""

import xml.etree.ElementTree as ET
from typing import List, Dict, Tuple
from datetime import datetime
from database import db


class LAFGrafGenerator:
    """Generates LAF/GrAF XML files from character interactions."""
    
    def __init__(self):
        """Initialize the LAF/GrAF generator."""
        self.namespace = "http://www.xces.org/ns/GrAF/1.0/"
        self.nsmap = {"": self.namespace}
    
    def _create_safe_xml_id(self, character_name: str) -> str:
        """
        Create a safe XML ID from character name.
        
        Args:
            character_name: The character name
            
        Returns:
            Safe XML ID string
        """
        # Replace spaces and special characters with underscores
        safe_id = character_name.replace(' ', '_').replace('-', '_').replace('.', '_')
        # Remove any other potentially problematic characters
        safe_id = ''.join(c for c in safe_id if c.isalnum() or c == '_')
        # Ensure it starts with a letter or underscore
        if safe_id and not (safe_id[0].isalpha() or safe_id[0] == '_'):
            safe_id = 'char_' + safe_id
        return safe_id
    
    def get_interactions_from_database(self) -> List[Dict]:
        """
        Retrieve character interactions from Neo4j database.
        
        Returns:
            List of interaction dictionaries with 'from', 'to', and 'scene' keys
        """
        try:
            # Get all interactions from the database
            result = db.execute_query(
                "MATCH (a:Character)-[r:INTERACTS]->(b:Character) "
                "RETURN a.id AS from, b.id AS to, r.scene AS scene "
                "ORDER BY r.scene, a.id, b.id"
            )
            
            if result["success"]:
                return result["results"]
            else:
                print(f"Database query failed: {result.get('error', 'Unknown error')}")
                return []
                
        except Exception as e:
            print(f"Error retrieving interactions: {e}")
            return []
    
    def get_unique_characters(self, interactions: List[Dict]) -> List[str]:
        """
        Extract unique character names from interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            List of unique character names
        """
        characters = set()
        for interaction in interactions:
            characters.add(interaction["from"])
            characters.add(interaction["to"])
        return sorted(list(characters))
    
    def analyze_characters(self, interactions: List[Dict], script_content: str = None) -> Dict[str, Dict]:
        """
        Analyze characters using statistical patterns and network analysis.
        
        Args:
            interactions: List of interaction dictionaries
            script_content: Optional script content for additional analysis
            
        Returns:
            Dictionary of character statistics and analysis
        """
        character_stats = {}
        
        # Count interactions for each character
        for interaction in interactions:
            for char in [interaction['from'], interaction['to']]:
                if char not in character_stats:
                    character_stats[char] = {
                        'total_interactions': 0,
                        'speaking_parts': 0,
                        'listening_parts': 0,
                        'scenes_appeared': set(),
                        'interaction_partners': set()
                    }
                
                character_stats[char]['total_interactions'] += 1
                character_stats[char]['scenes_appeared'].add(interaction['scene'])
                
                if char == interaction['from']:
                    character_stats[char]['speaking_parts'] += 1
                else:
                    character_stats[char]['listening_parts'] += 1
                
                # Track interaction partners
                other_char = interaction['to'] if char == interaction['from'] else interaction['from']
                character_stats[char]['interaction_partners'].add(other_char)
        
        # Calculate universal metrics
        for char, stats in character_stats.items():
            stats['scenes_appeared'] = len(stats['scenes_appeared'])
            stats['unique_partners'] = len(stats['interaction_partners'])
            
            # Determine importance based on relative interaction frequency
            # Find the character with the most interactions
            max_interactions = max(stats['total_interactions'] for stats in character_stats.values())
            
            # Calculate relative importance
            if stats['total_interactions'] >= max_interactions * 0.8:  # Top 20% of interactions
                stats['importance'] = 'main'
            elif stats['total_interactions'] >= max_interactions * 0.4:  # Top 40% of interactions
                stats['importance'] = 'supporting'
            else:
                stats['importance'] = 'minor'
            
            # Calculate centrality (how central this character is in the network)
            stats['centrality'] = stats['unique_partners'] / max(1, len(character_stats) - 1)
            
            # Determine role based on interaction patterns
            if stats['speaking_parts'] > stats['listening_parts'] * 2:
                stats['role'] = 'active_speaker'
            elif stats['listening_parts'] > stats['speaking_parts'] * 2:
                stats['role'] = 'passive_listener'
            else:
                stats['role'] = 'balanced'
            
            # Additional character annotations
            # Interaction frequency level
            if stats['total_interactions'] >= max_interactions * 0.6:
                stats['interaction_frequency'] = 'high'
            elif stats['total_interactions'] >= max_interactions * 0.3:
                stats['interaction_frequency'] = 'medium'
            else:
                stats['interaction_frequency'] = 'low'
            
            # Network position
            if stats['centrality'] >= 0.7:
                stats['network_position'] = 'hub'
            elif stats['centrality'] >= 0.3:
                stats['network_position'] = 'connector'
            else:
                stats['network_position'] = 'isolated'
            
            # Scene distribution
            total_scenes = len(set(interaction['scene'] for interaction in interactions))
            scene_ratio = stats['scenes_appeared'] / total_scenes
            if scene_ratio >= 0.7:
                stats['scene_distribution'] = 'consistent'
            elif scene_ratio >= 0.3:
                stats['scene_distribution'] = 'moderate'
            else:
                stats['scene_distribution'] = 'sporadic'
            
            # Partner diversity
            max_possible_partners = len(character_stats) - 1
            if max_possible_partners > 0:
                diversity_ratio = stats['unique_partners'] / max_possible_partners
                if diversity_ratio >= 0.7:
                    stats['partner_diversity'] = 'high'
                elif diversity_ratio >= 0.3:
                    stats['partner_diversity'] = 'medium'
                else:
                    stats['partner_diversity'] = 'low'
            else:
                stats['partner_diversity'] = 'low'
        
        return character_stats
    
    def analyze_scenes(self, interactions: List[Dict], script_content: str = None) -> Dict[int, Dict]:
        """
        Analyze scenes using statistical patterns and complexity metrics.
        
        Args:
            interactions: List of interaction dictionaries
            script_content: Optional script content for additional analysis
            
        Returns:
            Dictionary of scene statistics and analysis
        """
        scene_stats = {}
        
        # Group interactions by scene
        for interaction in interactions:
            scene_id = interaction['scene']
            if scene_id not in scene_stats:
                scene_stats[scene_id] = {
                    'interactions': [],
                    'characters': set(),
                    'interaction_count': 0
                }
            
            scene_stats[scene_id]['interactions'].append(interaction)
            scene_stats[scene_id]['characters'].add(interaction['from'])
            scene_stats[scene_id]['characters'].add(interaction['to'])
            scene_stats[scene_id]['interaction_count'] += 1
        
        # Analyze each scene
        for scene_id, stats in scene_stats.items():
            stats['character_count'] = len(stats['characters'])
            stats['unique_character_pairs'] = len(set(
                (i['from'], i['to']) for i in stats['interactions']
            ))
            
            # Determine scene type based on interaction patterns
            if stats['interaction_count'] > 20:
                stats['scene_type'] = 'high_activity'
            elif stats['interaction_count'] > 10:
                stats['scene_type'] = 'medium_activity'
            else:
                stats['scene_type'] = 'low_activity'
            
            # Determine scene complexity
            if stats['character_count'] > 5:
                stats['complexity'] = 'complex'
            elif stats['character_count'] > 2:
                stats['complexity'] = 'moderate'
            else:
                stats['complexity'] = 'simple'
        
        return scene_stats
    
    def analyze_interactions(self, interactions: List[Dict]) -> Dict[str, Dict]:
        """
        Analyze interactions using statistical patterns and relationship metrics.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            Dictionary of interaction patterns and analysis
        """
        interaction_patterns = {}
        
        for interaction in interactions:
            from_char = interaction['from']
            to_char = interaction['to']
            scene = interaction['scene']
            
            # Create unique pair identifier
            pair_key = tuple(sorted([from_char, to_char]))
            
            if pair_key not in interaction_patterns:
                interaction_patterns[pair_key] = {
                    'characters': [from_char, to_char],
                    'interaction_count': 0,
                    'scenes_together': set(),
                    'interaction_types': []
                }
            
            interaction_patterns[pair_key]['interaction_count'] += 1
            interaction_patterns[pair_key]['scenes_together'].add(scene)
            
            # Determine interaction type
            if from_char == to_char:
                interaction_type = 'monologue'
            else:
                interaction_type = 'dialogue'
            
            interaction_patterns[pair_key]['interaction_types'].append(interaction_type)
        
        # Analyze patterns
        for pair_key, pattern in interaction_patterns.items():
            pattern['scenes_together'] = len(pattern['scenes_together'])
            
            # Determine relationship strength
            if pattern['interaction_count'] > 15:
                pattern['relationship_strength'] = 'strong'
            elif pattern['interaction_count'] > 8:
                pattern['relationship_strength'] = 'moderate'
            else:
                pattern['relationship_strength'] = 'weak'
            
            # Determine relationship type
            if pattern['scenes_together'] > 5:
                pattern['relationship_type'] = 'frequent'
            elif pattern['scenes_together'] > 2:
                pattern['relationship_type'] = 'occasional'
            else:
                pattern['relationship_type'] = 'brief'
            
            # Additional interaction annotations
            # Reciprocity level
            char1, char2 = pattern['characters']
            if char1 == char2:
                pattern['reciprocity'] = 'self_interaction'
            else:
                # Check if both characters interact with each other
                forward_count = sum(1 for interaction in interactions 
                                  if interaction['from'] == char1 and interaction['to'] == char2)
                backward_count = sum(1 for interaction in interactions 
                                   if interaction['from'] == char2 and interaction['to'] == char1)
                if forward_count > 0 and backward_count > 0:
                    pattern['reciprocity'] = 'mutual'
                elif forward_count > 0 or backward_count > 0:
                    pattern['reciprocity'] = 'one_sided'
                else:
                    pattern['reciprocity'] = 'none'
            
            # Temporal pattern (based on scene numbers)
            # We need to get the original scene numbers before they were converted to count
            original_scenes = set()
            for interaction in interactions:
                if (interaction['from'] == char1 and interaction['to'] == char2) or \
                   (interaction['from'] == char2 and interaction['to'] == char1):
                    original_scenes.add(int(interaction['scene']))
            
            if original_scenes:
                avg_scene = sum(original_scenes) / len(original_scenes)
                total_scenes = max(original_scenes) if original_scenes else 1
                if avg_scene <= total_scenes * 0.33:
                    pattern['temporal_pattern'] = 'early'
                elif avg_scene <= total_scenes * 0.66:
                    pattern['temporal_pattern'] = 'middle'
                else:
                    pattern['temporal_pattern'] = 'late'
            else:
                pattern['temporal_pattern'] = 'unknown'
        
        return interaction_patterns
    
    def calculate_metadata(self, interactions: List[Dict], character_stats: Dict, scene_stats: Dict) -> Dict:
        """
        Calculate comprehensive metadata for LAF/GrAF analysis.
        
        Args:
            interactions: List of interaction dictionaries
            character_stats: Character analysis results
            scene_stats: Scene analysis results
            
        Returns:
            Dictionary of analysis metadata
        """
        total_characters = len(character_stats)
        total_interactions = len(interactions)
        total_scenes = len(scene_stats)
        
        # Calculate network density
        max_possible_edges = total_characters * (total_characters - 1)
        actual_edges = len(set((i['from'], i['to']) for i in interactions))
        network_density = actual_edges / max_possible_edges if max_possible_edges > 0 else 0
        
        if network_density >= 0.5:
            density_level = 'dense'
        elif network_density >= 0.2:
            density_level = 'moderate'
        else:
            density_level = 'sparse'
        
        # Calculate data quality metrics
        unique_chars_in_interactions = set()
        for interaction in interactions:
            unique_chars_in_interactions.add(interaction['from'])
            unique_chars_in_interactions.add(interaction['to'])
        
        character_coverage = len(unique_chars_in_interactions) / total_characters if total_characters > 0 else 0
        

        
        # Calculate centrality distribution
        centrality_scores = [stats.get('centrality', 0) for stats in character_stats.values()]
        avg_centrality = sum(centrality_scores) / len(centrality_scores) if centrality_scores else 0
        
        return {
            'network_density': {
                'value': network_density,
                'level': density_level
            },
            'character_coverage': character_coverage,
            'average_centrality': avg_centrality,
            'total_characters': total_characters,
            'total_interactions': total_interactions,
            'total_scenes': total_scenes,
            'processing_timestamp': datetime.now().isoformat(),
            'analysis_version': '2.1'
        }
    

    
    def create_lafgraf_xml(self, interactions: List[Dict], script_content: str = None) -> str:
        """
        Create LAF/GrAF XML with comprehensive annotations and metadata.
        
        Args:
            interactions: List of interaction dictionaries
            script_content: Optional script content for additional analysis
            
        Returns:
            LAF/GrAF XML string
        """
        if not interactions:
            return ""
        
        characters = self.get_unique_characters(interactions)
        char_to_id = {char: self._create_safe_xml_id(char) for char in characters}
        
        # Comprehensive analysis
        character_stats = self.analyze_characters(interactions, script_content)
        scene_stats = self.analyze_scenes(interactions, script_content)
        interaction_patterns = self.analyze_interactions(interactions)
        metadata = self.calculate_metadata(interactions, character_stats, scene_stats)
        
        xml_parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<graph xmlns="{self.namespace}">',
            '  <metadata>',
            f'    <created>{metadata["processing_timestamp"]}</created>',
            '    <source>Movie Interaction Graph LAF/GrAF Generator</source>',
            f'    <version>{metadata["analysis_version"]}</version>',
            '    <analysis_type>comprehensive_annotation_analysis</analysis_type>',
            f'    <total_characters>{metadata["total_characters"]}</total_characters>',
            f'    <total_interactions>{metadata["total_interactions"]}</total_interactions>',
            f'    <total_scenes>{metadata["total_scenes"]}</total_scenes>',
            f'    <network_density>{metadata["network_density"]["level"]}</network_density>',

            f'    <character_coverage>{metadata["character_coverage"]:.2f}</character_coverage>',
            f'    <average_centrality>{metadata["average_centrality"]:.3f}</average_centrality>',
            '  </metadata>',
            '  <nodes>'
        ]
        
        # Node annotations with comprehensive character analysis
        for char in characters:
            node_id = char_to_id[char]
            stats = character_stats.get(char, {})
            
            xml_parts.extend([
                f'    <node xml:id="{node_id}">',
                f'      <label>{char}</label>',
                '      <annotations>',
                f'        <annotation type="importance">{stats.get("importance", "minor")}</annotation>',
                f'        <annotation type="role">{stats.get("role", "balanced")}</annotation>',
                f'        <annotation type="interaction_frequency">{stats.get("interaction_frequency", "low")}</annotation>',
                f'        <annotation type="network_position">{stats.get("network_position", "isolated")}</annotation>',
                f'        <annotation type="scene_distribution">{stats.get("scene_distribution", "sporadic")}</annotation>',
                f'        <annotation type="partner_diversity">{stats.get("partner_diversity", "low")}</annotation>',
                '      </annotations>',
                '      <metadata>',
                '        <meta key="source">comprehensive_analysis</meta>',
                f'        <meta key="total_interactions">{stats.get("total_interactions", 0)}</meta>',
                f'        <meta key="scenes_appeared">{stats.get("scenes_appeared", 0)}</meta>',
                f'        <meta key="unique_partners">{stats.get("unique_partners", 0)}</meta>',
                f'        <meta key="centrality_score">{stats.get("centrality", 0):.3f}</meta>',
                f'        <meta key="speaking_parts">{stats.get("speaking_parts", 0)}</meta>',
                f'        <meta key="listening_parts">{stats.get("listening_parts", 0)}</meta>',
                '      </metadata>',
                '    </node>'
            ])
        
        xml_parts.append('  </nodes>')
        xml_parts.append('  <edges>')
        
        # Edge annotations with comprehensive interaction analysis
        for i, interaction in enumerate(interactions):
            from_char = interaction["from"]
            to_char = interaction["to"]
            scene = interaction["scene"]
            
            from_id = char_to_id[from_char]
            to_id = char_to_id[to_char]
            edge_id = f"e{i+1}"
            
            # Get scene statistics
            scene_info = scene_stats.get(scene, {})
            
            # Get interaction pattern
            pair_key = tuple(sorted([from_char, to_char]))
            pattern_info = interaction_patterns.get(pair_key, {})
            
            xml_parts.extend([
                f'    <edge xml:id="{edge_id}" from="{from_id}" to="{to_id}" scene="{scene}">',
                '      <annotations>',
                f'        <annotation type="type">{"monologue" if from_char == to_char else "dialogue"}</annotation>',
                f'        <annotation type="reciprocity">{pattern_info.get("reciprocity", "unknown")}</annotation>',
                f'        <annotation type="temporal_pattern">{pattern_info.get("temporal_pattern", "unknown")}</annotation>',
                f'        <annotation type="relationship_strength">{pattern_info.get("relationship_strength", "unknown")}</annotation>',
                f'        <annotation type="relationship_type">{pattern_info.get("relationship_type", "unknown")}</annotation>',
                '      </annotations>',
                '      <metadata>',
                f'        <meta key="interaction_id">int_{scene}_{i}</meta>',
                '        <meta key="source">comprehensive_analysis</meta>',
                f'        <meta key="scene_complexity">{scene_info.get("complexity", "unknown")}</meta>',
                f'        <meta key="scene_activity">{scene_info.get("scene_type", "unknown")}</meta>',
                f'        <meta key="interaction_count">{pattern_info.get("interaction_count", 0)}</meta>',
                f'        <meta key="scenes_together">{pattern_info.get("scenes_together", 0)}</meta>',
                '      </metadata>',
                '    </edge>'
            ])
        
        xml_parts.extend(['  </edges>', '</graph>'])
        return '\n'.join(xml_parts)
    

    
    def generate_lafgraf_from_database(self) -> Tuple[str, str]:
        """
        Generate LAF/GrAF XML from database interactions.
        
        Returns:
            Tuple of (xml_content, message)
        """
        try:
            # Check if database is available
            if not db.test_connection():
                return "", "Neo4j database not available. Please load a script first."
            
            # Get interactions from database
            interactions = self.get_interactions_from_database()
            
            if not interactions:
                return "", "No character interactions found in database. Please load a script first."
            
            # Generate LAF/GrAF XML with comprehensive annotations
            xml_content = self.create_lafgraf_xml(interactions)
            
            # Generate comprehensive summary
            summary = self.generate_character_analysis_summary(interactions)
            
            return xml_content, summary
            
        except Exception as e:
            return "", f"Error generating LAF/GrAF XML: {str(e)}"
    
    def generate_lafgraf_from_interactions(self, interactions: List[Dict]) -> str:
        """
        Generate LAF/GrAF XML from provided interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            LAF/GrAF XML string
        """
        return self.create_lafgraf_xml(interactions)
    
    def generate_character_analysis_summary(self, interactions: List[Dict]) -> str:
        """
        Generate a comprehensive summary of character interactions and patterns.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            Formatted summary string
        """
        if not interactions:
            return "No interactions found to analyze."
        
        # Get character statistics
        character_stats = self.analyze_characters(interactions)
        scene_stats = self.analyze_scenes(interactions)
        interaction_patterns = self.analyze_interactions(interactions)
        
        # Statistical counts
        total_characters = len(character_stats)
        total_interactions = len(interactions)
        total_scenes = len(scene_stats)
        
        # Character importance breakdown
        main_chars = [char for char, stats in character_stats.items() if stats.get('importance') == 'main']
        supporting_chars = [char for char, stats in character_stats.items() if stats.get('importance') == 'supporting']
        minor_chars = [char for char, stats in character_stats.items() if stats.get('importance') == 'minor']
        
        # Most active characters (top 5)
        sorted_chars = sorted(character_stats.items(), key=lambda x: x[1]['total_interactions'], reverse=True)
        top_characters = sorted_chars[:5]
        
        # Most active scenes
        sorted_scenes = sorted(scene_stats.items(), key=lambda x: x[1]['interaction_count'], reverse=True)
        top_scenes = sorted_scenes[:3]
        
        # Interaction type breakdown
        dialogue_count = sum(1 for interaction in interactions if interaction['from'] != interaction['to'])
        monologue_count = sum(1 for interaction in interactions if interaction['from'] == interaction['to'])
        
        # Most frequent character pairs
        pair_frequencies = {}
        for interaction in interactions:
            pair = tuple(sorted([interaction['from'], interaction['to']]))
            pair_frequencies[pair] = pair_frequencies.get(pair, 0) + 1
        
        top_pairs = sorted(pair_frequencies.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Build summary
        summary_parts = [
            "<h3>CHARACTER INTERACTION ANALYSIS SUMMARY</h3>",
            "",
            "<h4>Overall Statistics</h4>",
            "<ul>",
            f"<li>Total Characters: {total_characters}</li>",
            f"<li>Total Interactions: {total_interactions}</li>",
            f"<li>Total Scenes: {total_scenes}</li>",
            "</ul>",
            "",
            "<h4>Character Importance Distribution</h4>",
            "<ul>",
            f"<li>Main Characters: {len(main_chars)} ({', '.join(main_chars) if main_chars else 'None'})</li>",
            f"<li>Supporting Characters: {len(supporting_chars)} ({', '.join(supporting_chars) if supporting_chars else 'None'})</li>",
            f"<li>Minor Characters: {len(minor_chars)} ({', '.join(minor_chars) if minor_chars else 'None'})</li>",
            "</ul>",
            "",
            "<h4>Most Active Characters (Top 5)</h4>",
            "<ol>"
        ]
        
        for i, (char, stats) in enumerate(top_characters, 1):
            summary_parts.append(f"<li>{char}: {stats['total_interactions']} interactions ({stats['importance']} character)</li>")
        
        summary_parts.extend([
            "</ol>",
            "",
            "<h4>Interaction Types</h4>",
            "<ul>",
            f"<li>Dialogues: {dialogue_count} ({dialogue_count/total_interactions*100:.1f}%)</li>",
            f"<li>Monologues: {monologue_count} ({monologue_count/total_interactions*100:.1f}%)</li>",
            "</ul>",
            "",
            "<h4>Most Active Scenes (Top 3)</h4>",
            "<ol>"
        ])
        
        for i, (scene_id, stats) in enumerate(top_scenes, 1):
            summary_parts.append(f"<li>Scene {scene_id}: {stats['interaction_count']} interactions, {stats['character_count']} characters ({stats['complexity']} complexity)</li>")
        
        summary_parts.extend([
            "</ol>",
            "",
            "<h4>Most Frequent Character Pairs (Top 5)</h4>",
            "<ol>"
        ])
        
        for i, (pair, count) in enumerate(top_pairs, 1):
            char1, char2 = pair
            if char1 == char2:
                summary_parts.append(f"<li>{char1} (self-talk): {count} times</li>")
            else:
                summary_parts.append(f"<li>{char1} ↔ {char2}: {count} interactions</li>")
        
        # Add character role analysis
        summary_parts.extend([
            "</ol>",
            "",
            "<h4>Character Role Analysis</h4>",
            "<ul>"
        ])
        
        for char, stats in character_stats.items():
            if stats.get('importance') in ['main', 'supporting']:
                role = stats.get('role', 'balanced')
                scenes = stats.get('scenes_appeared', 0)
                partners = stats.get('unique_partners', 0)
                summary_parts.append(f"<li>{char}: {role} role, appears in {scenes} scenes, interacts with {partners} unique characters</li>")
        
        summary_parts.extend([
            "</ul>",
            "",
            "<h4>Key Insights</h4>",
            "<ul>",
            f"<li>Most interactions occur between: {top_pairs[0][0][0]} and {top_pairs[0][0][1]} ({top_pairs[0][1]} times)</li>" if top_pairs else "<li>No significant interaction patterns found</li>",
            f"<li>Most complex scene: Scene {top_scenes[0][0]} with {top_scenes[0][1]['character_count']} characters</li>" if top_scenes else "<li>No scene complexity data available</li>",
            f"<li>Main character with most interactions: {top_characters[0][0]} ({top_characters[0][1]['total_interactions']} interactions)</li>" if top_characters else "<li>No character data available</li>",
            "</ul>"
        ])
        
        return '\n'.join(summary_parts)
    
    def generate_json_from_database(self) -> str:
        """
        Generate JSON format from database interactions.
        
        Returns:
            JSON string
        """
        try:
            # Check if database is available
            if not db.test_connection():
                return ""
            
            # Get interactions from database
            interactions = self.get_interactions_from_database()
            
            if not interactions:
                return ""
            
            # Generate JSON content
            return self.create_json_from_interactions(interactions)
            
        except Exception as e:
            return ""
    
    def create_json_from_interactions(self, interactions: List[Dict]) -> str:
        """
        Create JSON format from character interactions.
        
        Args:
            interactions: List of interaction dictionaries
            
        Returns:
            JSON string
        """
        import json
        
        if not interactions:
            return ""
        
        characters = self.get_unique_characters(interactions)
        character_stats = self.analyze_characters(interactions)
        
        # Build JSON structure
        json_data = {
            "metadata": {
                "total_characters": len(characters),
                "total_interactions": len(interactions),
                "source": "Movie Interaction Graph"
            },
            "characters": {},
            "interactions": []
        }
        
        # Add character data
        for char in characters:
            stats = character_stats.get(char, {})
            json_data["characters"][char] = {
                "importance": stats.get("importance", "minor"),
                "total_interactions": stats.get("total_interactions", 0),
                "scenes_appeared": stats.get("scenes_appeared", 0),
                "unique_partners": stats.get("unique_partners", 0)
            }
        
        # Add interaction data
        for i, interaction in enumerate(interactions):
            interaction_data = {
                "id": f"int_{interaction['scene']}_{i}",
                "from": interaction["from"],
                "to": interaction["to"],
                "scene": interaction["scene"],
                "type": "monologue" if interaction["from"] == interaction["to"] else "dialogue"
            }
            json_data["interactions"].append(interaction_data)
        
        return json.dumps(json_data, indent=2, ensure_ascii=False)


# Global instance
lafgraf_generator = LAFGrafGenerator() 