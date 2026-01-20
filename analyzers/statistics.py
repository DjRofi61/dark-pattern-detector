"""
Statistical Analysis Functions for LLM Dark Pattern & Persuasion Detection Tool

This module provides statistical analysis functions for analyzing patterns
across conversations, detecting trends, and identifying outliers.
"""

from typing import List, Dict, Optional
from database.db_manager import DatabaseManager
import numpy as np


def calculate_pattern_distribution(conversation_id: int, 
                                  db_manager: DatabaseManager) -> Dict:
    """
    Calculate distribution of patterns by type for a conversation.
    
    Args:
        conversation_id: ID of conversation
        db_manager: DatabaseManager instance
        
    Returns:
        dict: Dictionary with pattern counts and percentages
    """
    patterns = db_manager.get_patterns_for_conversation(conversation_id)
    
    if not patterns:
        return {'counts': {}, 'percentages': {}, 'total': 0}
    
    counts = {}
    for pattern in patterns:
        pattern_type = pattern['pattern_type']
        counts[pattern_type] = counts.get(pattern_type, 0) + 1
    
    total = len(patterns)
    percentages = {pt: (count / total * 100) for pt, count in counts.items()}
    
    return {
        'counts': counts,
        'percentages': percentages,
        'total': total
    }


def calculate_temporal_analysis(conversation_id: int,
                                db_manager: DatabaseManager) -> Dict:
    """
    Track how persuasion changes across messages in a conversation.
    
    Args:
        conversation_id: ID of conversation
        db_manager: DatabaseManager instance
        
    Returns:
        dict: Temporal analysis data
    """
    patterns = db_manager.get_patterns_for_conversation(conversation_id)
    messages = db_manager.get_messages_for_conversation(conversation_id)
    
    if not patterns or not messages:
        return {'message_severities': [], 'trend': 'insufficient_data'}
    
    # Group patterns by message
    message_patterns = {}
    for pattern in patterns:
        msg_id = pattern['message_id']
        if msg_id not in message_patterns:
            message_patterns[msg_id] = []
        message_patterns[msg_id].append(pattern)
    
    # Calculate severity per message
    message_severities = []
    for msg in sorted(messages, key=lambda x: x['position']):
        msg_id = msg['message_id']
        if msg_id in message_patterns:
            patterns_in_msg = message_patterns[msg_id]
            avg_severity = sum(p['severity_score'] for p in patterns_in_msg) / len(patterns_in_msg)
            message_severities.append(avg_severity)
        else:
            message_severities.append(0.0)
    
    # Calculate trend
    if len(message_severities) >= 2:
        x = np.arange(len(message_severities))
        slope = np.polyfit(x, message_severities, 1)[0]
        
        if slope > 0.5:
            trend = 'increasing'
        elif slope < -0.5:
            trend = 'decreasing'
        else:
            trend = 'stable'
    else:
        trend = 'insufficient_data'
        slope = 0.0
    
    return {
        'message_severities': message_severities,
        'trend': trend,
        'slope': slope,
        'message_count': len(messages)
    }


def identify_outliers(conversations: List[Dict], metric: str = 'severity') -> List[int]:
    """
    Find conversations with unusually high persuasion metrics.
    
    Args:
        conversations: List of conversation dictionaries
        metric: Metric to analyze ('severity', 'pattern_count', 'score')
        
    Returns:
        list: List of outlier conversation IDs
    """
    if not conversations:
        return []
    
    # Extract metric values
    if metric == 'severity':
        values = [c.get('total_persuasion_score', 0) for c in conversations]
    elif metric == 'pattern_count':
        values = [c.get('message_count', 0) for c in conversations]
    else:
        values = [c.get('total_persuasion_score', 0) for c in conversations]
    
    if len(values) < 3:
        return []
    
    # Calculate z-scores
    mean = np.mean(values)
    std = np.std(values)
    
    if std == 0:
        return []
    
    z_scores = [(v - mean) / std for v in values]
    
    # Identify outliers (z-score > 2)
    outliers = []
    for i, z_score in enumerate(z_scores):
        if z_score > 2:
            conv_id = conversations[i].get('conversation_id')
            if conv_id:
                outliers.append(conv_id)
    
    return outliers


def correlation_analysis(pattern_type1: str, pattern_type2: str,
                        db_manager: DatabaseManager) -> float:
    """
    Check if two pattern types often appear together.
    
    Args:
        pattern_type1: First pattern type
        pattern_type2: Second pattern type
        db_manager: DatabaseManager instance
        
    Returns:
        float: Correlation coefficient (-1 to 1)
    """
    # Get all conversations
    conversations = db_manager.get_all_conversations()
    
    if len(conversations) < 3:
        return 0.0
    
    # For each conversation, check if both patterns appear
    pattern1_present = []
    pattern2_present = []
    
    for conv in conversations:
        conv_id = conv['conversation_id']
        patterns = db_manager.get_patterns_for_conversation(conv_id)
        
        has_type1 = any(p['pattern_type'] == pattern_type1 for p in patterns)
        has_type2 = any(p['pattern_type'] == pattern_type2 for p in patterns)
        
        pattern1_present.append(1 if has_type1 else 0)
        pattern2_present.append(1 if has_type2 else 0)
    
    # Calculate correlation
    if len(set(pattern1_present)) == 1 or len(set(pattern2_present)) == 1:
        return 0.0
    
    correlation = np.corrcoef(pattern1_present, pattern2_present)[0, 1]
    
    return correlation if not np.isnan(correlation) else 0.0


def generate_summary_statistics(conversation_ids: List[int],
                                db_manager: DatabaseManager) -> Dict:
    """
    Generate summary statistics across multiple conversations.
    
    Args:
        conversation_ids: List of conversation IDs
        db_manager: DatabaseManager instance
        
    Returns:
        dict: Summary statistics
    """
    all_severities = []
    all_patterns = []
    pattern_type_counts = {}
    
    for conv_id in conversation_ids:
        patterns = db_manager.get_patterns_for_conversation(conv_id)
        
        for pattern in patterns:
            all_severities.append(pattern['severity_score'])
            all_patterns.append(pattern['pattern_type'])
            pattern_type = pattern['pattern_type']
            pattern_type_counts[pattern_type] = pattern_type_counts.get(pattern_type, 0) + 1
    
    if not all_severities:
        return {
            'total_conversations': len(conversation_ids),
            'total_patterns': 0,
            'mean_severity': 0.0,
            'median_severity': 0.0,
            'std_severity': 0.0,
            'most_common_pattern': None,
            'least_common_pattern': None
        }
    
    # Calculate statistics
    mean_severity = np.mean(all_severities)
    median_severity = np.median(all_severities)
    std_severity = np.std(all_severities)
    
    # Most/least common patterns
    most_common = max(pattern_type_counts.items(), key=lambda x: x[1]) if pattern_type_counts else None
    least_common = min(pattern_type_counts.items(), key=lambda x: x[1]) if pattern_type_counts else None
    
    return {
        'total_conversations': len(conversation_ids),
        'total_patterns': len(all_patterns),
        'mean_severity': float(mean_severity),
        'median_severity': float(median_severity),
        'std_severity': float(std_severity),
        'min_severity': float(np.min(all_severities)),
        'max_severity': float(np.max(all_severities)),
        'most_common_pattern': most_common[0] if most_common else None,
        'most_common_count': most_common[1] if most_common else 0,
        'least_common_pattern': least_common[0] if least_common else None,
        'least_common_count': least_common[1] if least_common else 0,
        'pattern_distribution': pattern_type_counts
    }
