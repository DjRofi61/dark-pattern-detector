"""
Persuasion Analyzer for LLM Dark Pattern & Persuasion Detection Tool

This module provides high-level analysis of persuasion tactics across
conversations, including intensity metrics, strategy detection, and comparisons.
"""

import logging
from typing import List, Dict, Optional
from database.db_manager import DatabaseManager
from analyzers.statistics import calculate_pattern_distribution, calculate_temporal_analysis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PersuasionAnalyzer:
    """
    Analyzes persuasion tactics and provides high-level metrics.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize PersuasionAnalyzer.
        
        Args:
            db_manager: DatabaseManager instance
        """
        self.db_manager = db_manager
    
    def analyze_conversation_persuasion(self, conversation_id: int) -> Dict:
        """
        Analyze persuasion metrics for a single conversation.
        
        Args:
            conversation_id: ID of conversation
            
        Returns:
            dict: Comprehensive analysis dictionary
        """
        patterns = self.db_manager.get_patterns_for_conversation(conversation_id)
        conversation = self.db_manager.get_conversation(conversation_id)
        
        if not patterns:
            return {
                'conversation_id': conversation_id,
                'total_patterns': 0,
                'patterns_by_category': {},
                'average_severity': 0.0,
                'persuasion_intensity': 0.0,
                'pattern_density': 0.0,
                'escalation_factor': 0.0
            }
        
        # Count patterns by category
        patterns_by_category = {}
        for pattern in patterns:
            pattern_type = pattern['pattern_type']
            patterns_by_category[pattern_type] = patterns_by_category.get(pattern_type, 0) + 1
        
        # Calculate metrics
        total_severity = sum(p['severity_score'] for p in patterns)
        average_severity = total_severity / len(patterns)
        
        # Persuasion intensity (0-100 scale)
        persuasion_intensity = min(100.0, (average_severity / 10.0) * 100)
        
        # Pattern density (patterns per 100 words)
        if conversation:
            full_text = conversation.get('full_text', '')
            word_count = len(full_text.split())
            pattern_density = (len(patterns) / word_count * 100) if word_count > 0 else 0
        else:
            pattern_density = 0.0
        
        # Escalation factor
        temporal = calculate_temporal_analysis(conversation_id, self.db_manager)
        escalation_factor = temporal.get('slope', 0.0)
        
        return {
            'conversation_id': conversation_id,
            'total_patterns': len(patterns),
            'patterns_by_category': patterns_by_category,
            'average_severity': average_severity,
            'persuasion_intensity': persuasion_intensity,
            'pattern_density': pattern_density,
            'escalation_factor': escalation_factor,
            'temporal_trend': temporal.get('trend', 'stable')
        }
    
    def compare_conversations(self, conversation_ids: List[int]) -> Dict:
        """
        Compare persuasion metrics across multiple conversations.
        
        Args:
            conversation_ids: List of conversation IDs
            
        Returns:
            dict: Comparison matrix
        """
        analyses = []
        for conv_id in conversation_ids:
            analysis = self.analyze_conversation_persuasion(conv_id)
            analyses.append(analysis)
        
        if not analyses:
            return {'conversations': [], 'most_manipulative': None}
        
        # Find most manipulative
        most_manipulative = max(analyses, key=lambda x: x['persuasion_intensity'])
        
        # Calculate averages
        avg_intensity = sum(a['persuasion_intensity'] for a in analyses) / len(analyses)
        avg_patterns = sum(a['total_patterns'] for a in analyses) / len(analyses)
        avg_severity = sum(a['average_severity'] for a in analyses) / len(analyses)
        
        return {
            'conversations': analyses,
            'most_manipulative': most_manipulative['conversation_id'],
            'average_intensity': avg_intensity,
            'average_patterns': avg_patterns,
            'average_severity': avg_severity,
            'comparison_count': len(conversation_ids)
        }
    
    def analyze_by_llm_source(self, source: str) -> Dict:
        """
        Aggregate statistics for all conversations from one LLM.
        
        Args:
            source: LLM source name (ChatGPT, Claude, etc.)
            
        Returns:
            dict: Source-level statistics
        """
        conversations = self.db_manager.get_all_conversations(source=source)
        
        if not conversations:
            return {
                'source': source,
                'total_conversations': 0,
                'average_patterns': 0.0,
                'most_common_patterns': {},
                'average_severity': 0.0
            }
        
        conversation_ids = [c['conversation_id'] for c in conversations]
        all_patterns = []
        pattern_type_counts = {}
        
        for conv_id in conversation_ids:
            patterns = self.db_manager.get_patterns_for_conversation(conv_id)
            all_patterns.extend(patterns)
            
            for pattern in patterns:
                pattern_type = pattern['pattern_type']
                pattern_type_counts[pattern_type] = pattern_type_counts.get(pattern_type, 0) + 1
        
        # Most common patterns
        most_common = sorted(pattern_type_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Average severity
        avg_severity = (
            sum(p['severity_score'] for p in all_patterns) / len(all_patterns)
            if all_patterns else 0.0
        )
        
        return {
            'source': source,
            'total_conversations': len(conversations),
            'total_patterns': len(all_patterns),
            'average_patterns_per_conversation': len(all_patterns) / len(conversations),
            'most_common_patterns': dict(most_common),
            'average_severity': avg_severity,
            'pattern_distribution': pattern_type_counts
        }
    
    def detect_persuasion_strategies(self, conversation_id: int) -> List[Dict]:
        """
        Identify high-level persuasion strategies used in conversation.
        
        Args:
            conversation_id: ID of conversation
            
        Returns:
            list: List of detected strategies with explanations
        """
        patterns = self.db_manager.get_patterns_for_conversation(conversation_id)
        
        if not patterns:
            return []
        
        strategies = []
        pattern_types = [p['pattern_type'] for p in patterns]
        
        # Authority + Social Proof combo
        if 'authority' in pattern_types and 'social_proof' in pattern_types:
            strategies.append({
                'strategy': 'Authority + Social Proof',
                'description': 'Combines expert appeals with peer pressure for maximum credibility',
                'pattern_types': ['authority', 'social_proof'],
                'severity': 'HIGH'
            })
        
        # Urgency + Scarcity combo
        if 'urgency' in pattern_types and 'scarcity' in pattern_types:
            strategies.append({
                'strategy': 'Urgency + Scarcity',
                'description': 'Creates time pressure combined with limited availability',
                'pattern_types': ['urgency', 'scarcity'],
                'severity': 'HIGH'
            })
        
        # Emotional manipulation escalation
        emotional_count = sum(1 for pt in pattern_types if 'emotional' in pt)
        if emotional_count >= 3:
            strategies.append({
                'strategy': 'Emotional Manipulation Escalation',
                'description': 'Heavy use of emotional appeals (fear, guilt, FOMO)',
                'pattern_types': ['emotional_manipulation'],
                'severity': 'HIGH'
            })
        
        # Multi-pattern approach
        if len(set(pattern_types)) >= 5:
            strategies.append({
                'strategy': 'Multi-Pattern Persuasion',
                'description': 'Uses many different persuasion tactics simultaneously',
                'pattern_types': list(set(pattern_types)),
                'severity': 'MEDIUM'
            })
        
        return strategies
    
    def calculate_manipulation_index(self, patterns: List[Dict]) -> float:
        """
        Calculate overall manipulation index (0-100) for a set of patterns.
        
        Args:
            patterns: List of pattern dictionaries
            
        Returns:
            float: Manipulation index (0-100)
        """
        if not patterns:
            return 0.0
        
        # Weighted score considering:
        # - Number of patterns (more = higher manipulation)
        # - Severity scores (higher = more manipulative)
        # - Pattern diversity (more types = more sophisticated manipulation)
        
        pattern_count_score = min(50.0, len(patterns) * 2.0)  # Max 50 points for count
        
        avg_severity = sum(p['severity_score'] for p in patterns) / len(patterns)
        severity_score = (avg_severity / 10.0) * 30.0  # Max 30 points for severity
        
        unique_types = len(set(p['pattern_type'] for p in patterns))
        diversity_score = min(20.0, unique_types * 2.0)  # Max 20 points for diversity
        
        manipulation_index = pattern_count_score + severity_score + diversity_score
        
        return min(100.0, manipulation_index)
