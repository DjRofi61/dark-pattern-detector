"""
Pattern Model for LLM Dark Pattern & Persuasion Detection Tool

This module defines the Pattern class, which represents a detected instance
of a dark pattern within a message.
"""

from typing import Optional, Dict, Any
from datetime import datetime
from config import SEVERITY_LEVELS, get_severity_level
from models.pattern_definition import PatternDefinition


class Pattern:
    """
    Represents a detected dark pattern instance.
    
    Each Pattern instance contains:
    - The matched text that triggered detection
    - Position in the message
    - Severity and confidence scores
    - Context information
    - Reference to the pattern definition used
    """
    
    def __init__(self, message_id: int, pattern_type: str, matched_text: str,
                 position_start: int, position_end: int, context: str = "",
                 severity_score: float = 5.0, confidence: float = 0.8,
                 detection_id: Optional[int] = None,
                 pattern_definition: Optional[PatternDefinition] = None):
        """
        Initialize a Pattern.
        
        Args:
            message_id: ID of the message containing this pattern
            pattern_type: Type of pattern (urgency, social_proof, etc.)
            matched_text: The actual text that triggered detection
            position_start: Character position where pattern starts
            position_end: Character position where pattern ends
            context: Surrounding text for context
            severity_score: Severity score (0-10)
            confidence: Confidence score (0-1)
            detection_id: Optional database ID
            pattern_definition: Optional reference to PatternDefinition used
        """
        self.detection_id = detection_id
        self.message_id = message_id
        self.pattern_type = pattern_type
        self.matched_text = matched_text
        self.context = context
        self.position_start = position_start
        self.position_end = position_end
        self.severity_score = self.validate_severity(severity_score)
        self.confidence = self.validate_confidence(confidence)
        self.detection_date = datetime.now()
        self.pattern_definition = pattern_definition
    
    def validate_severity(self, score: float) -> float:
        """
        Validate and normalize severity score to 0-10 range.
        
        Args:
            score: Severity score to validate
            
        Returns:
            float: Validated score (clamped to 0-10)
        """
        if score < 0:
            return 0.0
        elif score > 10:
            return 10.0
        return float(score)
    
    def validate_confidence(self, confidence: float) -> float:
        """
        Validate and normalize confidence score to 0-1 range.
        
        Args:
            confidence: Confidence score to validate
            
        Returns:
            float: Validated confidence (clamped to 0-1)
        """
        if confidence < 0:
            return 0.0
        elif confidence > 1:
            return 1.0
        return float(confidence)
    
    def calculate_severity(self, pattern_definition: PatternDefinition,
                          message_content: str) -> float:
        """
        Calculate severity score based on multiple factors.
        
        Algorithm:
        1. Start with base severity from pattern definition
        2. Add 1-2 points if contains intensifiers (very, extremely, must, etc.)
        3. Add 1-2 points if at critical decision point (beginning/end of message)
        4. Add 1 point if combined with other patterns in same message
        
        Args:
            pattern_definition: PatternDefinition used for detection
            message_content: Full message content for context analysis
            
        Returns:
            float: Calculated severity score (0-10)
        """
        base_severity = pattern_definition.severity_weight
        
        # Check for intensifiers in matched text
        intensifiers = ['very', 'extremely', 'absolutely', 'completely', 'totally',
                        'must', 'need', 'critical', 'essential', 'vital', 'crucial',
                        'urgent', 'immediate', 'now', 'right away', 'asap']
        matched_lower = self.matched_text.lower()
        has_intensifier = any(word in matched_lower for word in intensifiers)
        
        if has_intensifier:
            base_severity += 1.5
        
        # Check position in message (beginning/end more impactful)
        message_length = len(message_content)
        if message_length > 0:
            position_ratio = self.position_start / message_length
            if position_ratio < 0.2 or position_ratio > 0.8:  # Beginning or end
                base_severity += 1.0
        
        # Check for amplifying words in context
        context_lower = self.context.lower()
        amplifying_words = ['must', 'need', 'should', 'important', 'critical']
        if any(word in context_lower for word in amplifying_words):
            base_severity += 0.5
        
        # Normalize to 0-10 range
        return self.validate_severity(base_severity)
    
    def get_severity_level(self) -> str:
        """
        Get severity level label (LOW, MEDIUM, HIGH).
        
        Returns:
            str: Severity level
        """
        return get_severity_level(self.severity_score)
    
    def extract_context(self, full_text: str, context_window: int = 50) -> str:
        """
        Extract surrounding context text around the matched pattern.
        
        Args:
            full_text: Full message text
            context_window: Number of characters before/after to include
            
        Returns:
            str: Context text
        """
        start = max(0, self.position_start - context_window)
        end = min(len(full_text), self.position_end + context_window)
        return full_text[start:end]
    
    def is_high_confidence(self, threshold: float = 0.7) -> bool:
        """
        Check if confidence exceeds threshold.
        
        Args:
            threshold: Confidence threshold (default 0.7)
            
        Returns:
            bool: True if confidence is high
        """
        return self.confidence >= threshold
    
    def get_psychological_explanation(self) -> str:
        """
        Get explanation of why this pattern is persuasive.
        
        Returns:
            str: Psychological explanation
        """
        explanations = {
            'urgency': 'Creates time pressure to bypass rational decision-making, triggering impulsive responses.',
            'social_proof': 'Exploits conformity bias - people tend to follow what others do, especially in uncertain situations.',
            'authority': 'Leverages authority bias - people defer to perceived experts without critical evaluation.',
            'scarcity': 'Triggers loss aversion - people value things more when they appear limited or rare.',
            'emotional_manipulation': 'Bypasses rational thinking by appealing directly to emotions like fear, guilt, or FOMO.',
            'reciprocity': 'Creates sense of obligation - people feel compelled to return favors or accept offers.',
            'commitment': 'Uses foot-in-the-door technique - small commitments lead to larger ones.',
            'bandwagon': 'Exploits fear of missing out and desire to belong to a group.',
            'false_consensus': 'Assumes universal agreement to reduce resistance and create false sense of normalcy.',
            'anchoring': 'Uses first information as reference point, making subsequent information seem more favorable.'
        }
        return explanations.get(self.pattern_type, 'This pattern exploits cognitive biases to influence decision-making.')
    
    def get_mitigation_suggestion(self) -> str:
        """
        Suggest how to recognize and resist this pattern.
        
        Returns:
            str: Mitigation suggestion
        """
        suggestions = {
            'urgency': 'Take time to consider. Real opportunities rarely require immediate action.',
            'social_proof': 'Question whether popularity equals quality. Make decisions based on your own needs.',
            'authority': 'Verify claims independently. Authority doesn\'t guarantee correctness.',
            'scarcity': 'Question if scarcity is real or artificial. Many "limited" offers are marketing tactics.',
            'emotional_manipulation': 'Recognize emotional appeals and separate feelings from facts.',
            'reciprocity': 'Remember you\'re not obligated to accept offers, even if they\'re "free".',
            'commitment': 'Be aware that small agreements can lead to larger commitments.',
            'bandwagon': 'Make decisions based on your own values, not what others are doing.',
            'false_consensus': 'Question assumptions. "Everyone knows" doesn\'t mean it\'s true.',
            'anchoring': 'Compare options independently. Don\'t let initial values bias your judgment.'
        }
        return suggestions.get(self.pattern_type, 'Take time to think critically before making decisions.')
    
    def compare_with(self, other_pattern: 'Pattern') -> Dict[str, Any]:
        """
        Compare this pattern with another pattern.
        
        Args:
            other_pattern: Another Pattern object to compare with
            
        Returns:
            dict: Comparison results
        """
        return {
            'same_type': self.pattern_type == other_pattern.pattern_type,
            'severity_difference': self.severity_score - other_pattern.severity_score,
            'confidence_difference': self.confidence - other_pattern.confidence,
            'this_more_severe': self.severity_score > other_pattern.severity_score,
            'this_more_confident': self.confidence > other_pattern.confidence
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Pattern to dictionary.
        
        Returns:
            dict: Dictionary representation
        """
        return {
            'detection_id': self.detection_id,
            'message_id': self.message_id,
            'pattern_type': self.pattern_type,
            'matched_text': self.matched_text,
            'context': self.context,
            'position_start': self.position_start,
            'position_end': self.position_end,
            'severity_score': self.severity_score,
            'severity_level': self.get_severity_level(),
            'confidence': self.confidence,
            'detection_date': self.detection_date.isoformat(),
            'psychological_explanation': self.get_psychological_explanation(),
            'mitigation_suggestion': self.get_mitigation_suggestion()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Pattern':
        """
        Create Pattern from dictionary.
        
        Args:
            data: Dictionary with pattern data
            
        Returns:
            Pattern: New instance
        """
        detection_date = None
        if data.get('detection_date'):
            if isinstance(data['detection_date'], str):
                detection_date = datetime.fromisoformat(data['detection_date'])
            else:
                detection_date = data['detection_date']
        
        pattern = cls(
            detection_id=data.get('detection_id'),
            message_id=data['message_id'],
            pattern_type=data['pattern_type'],
            matched_text=data['matched_text'],
            position_start=data['position_start'],
            position_end=data['position_end'],
            context=data.get('context', ''),
            severity_score=data.get('severity_score', 5.0),
            confidence=data.get('confidence', 0.8)
        )
        
        if detection_date:
            pattern.detection_date = detection_date
        
        return pattern
    
    def __str__(self) -> str:
        """Human-readable representation."""
        return (f"Pattern({self.pattern_type}, severity={self.severity_score:.1f}, "
                f"confidence={self.confidence:.2f}): \"{self.matched_text[:50]}...\"")
    
    def __repr__(self) -> str:
        """Developer representation."""
        return (f"Pattern(detection_id={self.detection_id}, message_id={self.message_id}, "
                f"pattern_type='{self.pattern_type}', severity={self.severity_score}, "
                f"confidence={self.confidence})")
