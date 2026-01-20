"""
Severity Calculation Utilities for LLM Dark Pattern & Persuasion Detection Tool

This module provides functions for calculating and adjusting severity scores
based on various factors like intensifiers, context, and pattern combinations.
"""

from typing import List
from models.pattern import Pattern
from models.pattern_definition import PatternDefinition
from utils.text_processor import detect_intensifiers
from config import INTENSIFIER_WORDS


def calculate_base_severity(pattern_type: str, 
                           pattern_definition: PatternDefinition) -> float:
    """
    Get base severity from pattern definition.
    
    Args:
        pattern_type: Type of pattern
        pattern_definition: PatternDefinition object
        
    Returns:
        float: Base severity score
    """
    return pattern_definition.severity_weight


def adjust_for_intensifiers(matched_text: str, base_severity: float) -> float:
    """
    Adjust severity based on presence of intensifier words.
    
    Args:
        matched_text: The matched text
        base_severity: Base severity score
        
    Returns:
        float: Adjusted severity score
    """
    intensifiers_found = detect_intensifiers(matched_text)
    
    if intensifiers_found:
        # Multiple intensifiers increase severity more
        adjustment = min(2.0, len(intensifiers_found) * 0.5)
        return min(10.0, base_severity + adjustment)
    
    return base_severity


def adjust_for_context(matched_text: str, full_message: str, 
                      base_severity: float) -> float:
    """
    Adjust severity based on context (recommendation, decision point, etc.).
    
    Args:
        matched_text: The matched text
        full_message: Full message content
        base_severity: Base severity score
        
    Returns:
        float: Adjusted severity score
    """
    adjusted = base_severity
    
    # Check if it's a recommendation or directive
    recommendation_words = ['should', 'must', 'need', 'recommend', 'suggest', 
                           'advise', 'urge', 'encourage']
    message_lower = full_message.lower()
    if any(word in message_lower for word in recommendation_words):
        adjusted += 1.0
    
    # Check if at decision point (beginning or end of message)
    match_position = full_message.find(matched_text)
    if match_position != -1:
        message_length = len(full_message)
        if message_length > 0:
            position_ratio = match_position / message_length
            if position_ratio < 0.2:  # Beginning
                adjusted += 1.0
            elif position_ratio > 0.8:  # End
                adjusted += 0.5
    
    # Check for question context (patterns in questions may be less manipulative)
    if '?' in full_message:
        # Slight reduction if it's a question
        adjusted -= 0.3
    
    return max(0.0, min(10.0, adjusted))


def adjust_for_combinations(pattern: Pattern, 
                           all_patterns_in_message: List[Pattern]) -> float:
    """
    Adjust severity if multiple patterns appear together.
    
    Args:
        pattern: Current pattern
        all_patterns_in_message: All patterns detected in the message
        
    Returns:
        float: Adjusted severity score
    """
    if len(all_patterns_in_message) <= 1:
        return pattern.severity_score
    
    # Check if other patterns are nearby (within 100 characters)
    nearby_patterns = [
        p for p in all_patterns_in_message
        if p != pattern and abs(p.position_start - pattern.position_start) < 100
    ]
    
    if nearby_patterns:
        # Increase severity when combined with other patterns
        multiplier = 1.0 + (len(nearby_patterns) * 0.2)
        adjusted = pattern.severity_score * multiplier
        return min(10.0, adjusted)
    
    return pattern.severity_score


def normalize_severity(raw_score: float) -> float:
    """
    Ensure severity score stays in 0-10 range.
    
    Args:
        raw_score: Raw severity score
        
    Returns:
        float: Normalized score (0-10)
    """
    return max(0.0, min(10.0, raw_score))
