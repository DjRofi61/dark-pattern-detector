"""
Keyword-based Pattern Detector for LLM Dark Pattern & Persuasion Detection Tool

This module provides keyword-based detection of dark patterns by searching
for specific trigger words and phrases in text.
"""

import re
from typing import List, Tuple, Optional
from models.pattern_definition import PatternDefinition


class KeywordDetector:
    """
    Detects dark patterns using keyword matching.
    
    Searches for keywords from pattern definitions in text and returns
    matches with positions and confidence scores.
    """
    
    def __init__(self, pattern_definitions: List[PatternDefinition]):
        """
        Initialize KeywordDetector with pattern definitions.
        
        Args:
            pattern_definitions: List of PatternDefinition objects
        """
        self.pattern_definitions = pattern_definitions
        self._build_keyword_index()
    
    def _build_keyword_index(self):
        """Build an index of keywords by pattern type for faster lookup."""
        self.keyword_index = {}
        for pattern_def in self.pattern_definitions:
            if not pattern_def.is_active:
                continue
            pattern_type = pattern_def.pattern_type
            self.keyword_index[pattern_type] = [
                keyword.lower() for keyword in pattern_def.keywords
            ]
    
    def detect_in_text(self, text: str, pattern_type: str) -> List[Tuple[str, int, int]]:
        """
        Search for keywords from a specific pattern type in text.
        
        Args:
            text: Text to search
            pattern_type: Type of pattern to detect
            
        Returns:
            list: List of tuples (matched_text, start_position, end_position)
        """
        if pattern_type not in self.keyword_index:
            return []
        
        text_lower = text.lower()
        matches = []
        keywords = self.keyword_index[pattern_type]
        
        for keyword in keywords:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword) + r'\b'
            for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                start = match.start()
                end = match.end()
                matched_text = text[start:end]  # Use original case
                matches.append((matched_text, start, end))
        
        # Remove overlapping matches (keep longest)
        matches = self._remove_overlaps(matches)
        
        return matches
    
    def detect_all_patterns(self, text: str) -> List[Tuple[str, str, int, int]]:
        """
        Check for all pattern types in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            list: List of tuples (pattern_type, matched_text, start, end)
        """
        all_matches = []
        
        for pattern_type in self.keyword_index.keys():
            matches = self.detect_in_text(text, pattern_type)
            for matched_text, start, end in matches:
                all_matches.append((pattern_type, matched_text, start, end))
        
        return all_matches
    
    def calculate_match_confidence(self, keyword: str, text: str, 
                                   context: str = "") -> float:
        """
        Calculate confidence score for a keyword match.
        
        Higher confidence for:
        - Exact matches
        - Matches in relevant context
        - Longer keywords
        
        Args:
            keyword: Matched keyword
            text: Full text
            context: Surrounding context
            
        Returns:
            float: Confidence score (0-1)
        """
        # Base confidence for exact keyword match
        confidence = 0.7
        
        # Longer keywords are more specific (higher confidence)
        if len(keyword.split()) > 1:  # Multi-word keyword
            confidence += 0.15
        
        # Check if keyword appears in intensifying context
        intensifiers = ['very', 'extremely', 'absolutely', 'must', 'need', 'critical']
        context_lower = context.lower()
        if any(intensifier in context_lower for intensifier in intensifiers):
            confidence += 0.1
        
        # Clamp to 0-1
        return min(1.0, confidence)
    
    def _remove_overlaps(self, matches: List[Tuple[str, int, int]]) -> List[Tuple[str, int, int]]:
        """
        Remove overlapping matches, keeping the longest ones.
        
        Args:
            matches: List of (matched_text, start, end) tuples
            
        Returns:
            list: Non-overlapping matches
        """
        if not matches:
            return []
        
        # Sort by start position
        matches = sorted(matches, key=lambda x: (x[1], x[2]))
        
        non_overlapping = []
        current_start, current_end = matches[0][1], matches[0][2]
        current_text = matches[0][0]
        
        for text, start, end in matches[1:]:
            if start < current_end:  # Overlap
                # Keep the longer match
                if (end - start) > (current_end - current_start):
                    current_text, current_start, current_end = text, start, end
            else:  # No overlap
                non_overlapping.append((current_text, current_start, current_end))
                current_text, current_start, current_end = text, start, end
        
        # Add last match
        non_overlapping.append((current_text, current_start, current_end))
        
        return non_overlapping
