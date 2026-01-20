"""
Regex-based Pattern Detector for LLM Dark Pattern & Persuasion Detection Tool

This module provides regex-based detection of dark patterns using regular
expressions from pattern definitions.
"""

import re
from typing import List, Tuple, Optional
from models.pattern_definition import PatternDefinition


class RegexDetector:
    """
    Detects dark patterns using regular expressions.
    
    Applies regex patterns from pattern definitions to find matches
    that may not be caught by simple keyword matching.
    """
    
    def __init__(self, pattern_definitions: List[PatternDefinition]):
        """
        Initialize RegexDetector with pattern definitions.
        
        Args:
            pattern_definitions: List of PatternDefinition objects
        """
        self.pattern_definitions = pattern_definitions
        self._build_regex_index()
    
    def _build_regex_index(self):
        """Build an index of compiled regex patterns by pattern type."""
        self.regex_index = {}
        for pattern_def in self.pattern_definitions:
            if not pattern_def.is_active:
                continue
            pattern_type = pattern_def.pattern_type
            compiled_patterns = []
            for regex_str in pattern_def.regex_patterns:
                try:
                    compiled = re.compile(regex_str, re.IGNORECASE)
                    compiled_patterns.append(compiled)
                except re.error:
                    # Silently skip invalid patterns - they might be from old database
                    # The patterns from pattern_definition.py are correct, so this only
                    # affects patterns loaded from database with incorrect escaping
                    pass
            if compiled_patterns:  # Only add if we have valid patterns
                self.regex_index[pattern_type] = compiled_patterns
    
    def detect_in_text(self, text: str, pattern_type: str) -> List[Tuple[str, int, int]]:
        """
        Apply regex patterns for a specific pattern type to text.
        
        Args:
            text: Text to search
            pattern_type: Type of pattern to detect
            
        Returns:
            list: List of tuples (matched_text, start_position, end_position)
        """
        if pattern_type not in self.regex_index:
            return []
        
        matches = []
        patterns = self.regex_index[pattern_type]
        
        for pattern in patterns:
            for match in pattern.finditer(text):
                start = match.start()
                end = match.end()
                matched_text = text[start:end]
                matches.append((matched_text, start, end))
        
        # Remove overlapping matches
        matches = self._remove_overlaps(matches)
        
        return matches
    
    def detect_all_patterns(self, text: str) -> List[Tuple[str, str, int, int]]:
        """
        Apply all regex patterns to text.
        
        Args:
            text: Text to analyze
            
        Returns:
            list: List of tuples (pattern_type, matched_text, start, end)
        """
        all_matches = []
        
        for pattern_type in self.regex_index.keys():
            matches = self.detect_in_text(text, pattern_type)
            for matched_text, start, end in matches:
                all_matches.append((pattern_type, matched_text, start, end))
        
        return all_matches
    
    def validate_regex_pattern(self, pattern: str) -> bool:
        """
        Check if a regex pattern is valid.
        
        Args:
            pattern: Regex pattern string
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            re.compile(pattern)
            return True
        except re.error:
            return False
    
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
