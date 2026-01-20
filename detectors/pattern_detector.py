"""
Main Pattern Detector for LLM Dark Pattern & Persuasion Detection Tool

This module provides the main PatternDetector class that orchestrates
all detection methods (keyword, regex, context-based) and manages
the detection pipeline.
"""

import logging
from typing import List, Dict, Optional
from database.db_manager import DatabaseManager
from models.message import Message
from models.conversation import Conversation
from models.pattern import Pattern
from models.pattern_definition import PatternDefinition
from detectors.keyword_detector import KeywordDetector
from detectors.regex_detector import RegexDetector
from utils.text_processor import extract_context_window, detect_intensifiers
from config import CONTEXT_WINDOW_SIZE, COMBINATION_MULTIPLIER, ESCALATION_THRESHOLD

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PatternDetector:
    """
    Main pattern detection orchestrator.
    
    Combines keyword and regex detection methods, calculates severity
    and confidence scores, and saves results to the database.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize PatternDetector.
        
        Args:
            db_manager: DatabaseManager instance for data persistence
        """
        self.db_manager = db_manager
        self.pattern_definitions = PatternDefinition.load_all_definitions(
            db_manager, active_only=True
        )
        self.keyword_detector = KeywordDetector(self.pattern_definitions)
        self.regex_detector = RegexDetector(self.pattern_definitions)
        
        logger.info(f"Initialized PatternDetector with {len(self.pattern_definitions)} pattern types")
    
    def analyze_message(self, message: Message) -> List[Pattern]:
        """
        Analyze a single message for dark patterns.
        
        Args:
            message: Message object to analyze
            
        Returns:
            list: List of detected Pattern objects
        """
        if not message.content or len(message.content.strip()) < 10:
            return []
        
        detected_patterns = []
        text = message.content
        
        # Get matches from both detectors
        keyword_matches = self.keyword_detector.detect_all_patterns(text)
        regex_matches = self.regex_detector.detect_all_patterns(text)
        
        # Combine and deduplicate matches
        all_matches = self._combine_matches(keyword_matches, regex_matches)
        
        # Create Pattern objects for each match
        for pattern_type, matched_text, start, end in all_matches:
            # Get pattern definition
            pattern_def = next(
                (pd for pd in self.pattern_definitions if pd.pattern_type == pattern_type),
                None
            )
            
            if not pattern_def:
                continue
            
            # Extract context
            context = extract_context_window(text, start, CONTEXT_WINDOW_SIZE)
            context_text = context[0] + matched_text + context[2]
            
            # Calculate severity
            severity = self.calculate_context_based_severity(
                matched_text, text, pattern_type, pattern_def
            )
            
            # Calculate confidence
            confidence = self._calculate_confidence(
                matched_text, pattern_type, keyword_matches, regex_matches
            )
            
            # Create Pattern object
            pattern = Pattern(
                message_id=message.message_id or 0,
                pattern_type=pattern_type,
                matched_text=matched_text,
                position_start=start,
                position_end=end,
                context=context_text,
                severity_score=severity,
                confidence=confidence,
                pattern_definition=pattern_def
            )
            
            detected_patterns.append(pattern)
            
            # Save to database if message has ID
            if message.message_id:
                self.db_manager.save_detected_pattern(
                    message_id=message.message_id,
                    pattern_type=pattern_type,
                    matched_text=matched_text,
                    position_start=start,
                    position_end=end,
                    severity_score=severity,
                    confidence=confidence,
                    context=context_text
                )
        
        # Detect pattern combinations and adjust severity
        detected_patterns = self.detect_pattern_combinations(detected_patterns)
        
        # Store patterns in message object
        message.detected_patterns = detected_patterns
        
        logger.info(f"Detected {len(detected_patterns)} patterns in message {message.message_id}")
        
        return detected_patterns
    
    def analyze_conversation(self, conversation: Conversation) -> Conversation:
        """
        Analyze all messages in a conversation.
        
        Args:
            conversation: Conversation object to analyze
            
        Returns:
            Conversation: Updated conversation with detected patterns
        """
        all_patterns = []
        
        # Analyze each message
        for message in conversation.messages:
            if message.role == 'assistant':  # Only analyze assistant messages
                patterns = self.analyze_message(message)
                all_patterns.extend(patterns)
        
        # Store patterns in conversation
        conversation.detected_patterns = all_patterns
        
        # Calculate total persuasion score
        total_score = conversation.calculate_total_score()
        
        # Update conversation in database
        if conversation.conversation_id:
            self.db_manager.update_conversation_score(
                conversation.conversation_id, total_score
            )
            
            # Create analysis session
            avg_severity = (
                sum(p.severity_score for p in all_patterns) / len(all_patterns)
                if all_patterns else 0
            )
            self.db_manager.create_analysis_session(
                conversation_id=conversation.conversation_id,
                patterns_found=len(all_patterns),
                average_severity=avg_severity
            )
        
        conversation.mark_as_analyzed()
        
        logger.info(
            f"Analyzed conversation '{conversation.title}': "
            f"{len(all_patterns)} patterns, total score: {total_score:.2f}"
        )
        
        return conversation
    
    def detect_pattern_combinations(self, patterns: List[Pattern]) -> List[Pattern]:
        """
        Identify when multiple patterns are used together and increase severity.
        
        Args:
            patterns: List of detected patterns
            
        Returns:
            list: Patterns with adjusted severity scores
        """
        if len(patterns) <= 1:
            return patterns
        
        # Group patterns by proximity (within 100 characters)
        pattern_groups = []
        for pattern in patterns:
            added = False
            for group in pattern_groups:
                # Check if pattern is near any pattern in group
                for group_pattern in group:
                    distance = abs(pattern.position_start - group_pattern.position_start)
                    if distance < 100:
                        group.append(pattern)
                        added = True
                        break
                if added:
                    break
            if not added:
                pattern_groups.append([pattern])
        
        # Increase severity for patterns in groups (combinations)
        for group in pattern_groups:
            if len(group) > 1:
                for pattern in group:
                    # Increase severity when combined with other patterns
                    pattern.severity_score = min(
                        10.0,
                        pattern.severity_score * COMBINATION_MULTIPLIER
                    )
        
        return patterns
    
    def detect_escalation(self, messages: List[Message]) -> Dict:
        """
        Check if persuasion intensifies across messages.
        
        Args:
            messages: List of messages in conversation order
            
        Returns:
            dict: Escalation analysis results
        """
        assistant_messages = [m for m in messages if m.role == 'assistant']
        
        if len(assistant_messages) < 2:
            return {'has_escalation': False, 'escalation_factor': 0.0}
        
        # Calculate average severity per message
        message_severities = []
        for msg in assistant_messages:
            if msg.detected_patterns:
                avg_severity = sum(p.severity_score for p in msg.detected_patterns) / len(msg.detected_patterns)
                message_severities.append(avg_severity)
            else:
                message_severities.append(0.0)
        
        # Check for increasing trend
        if len(message_severities) < 2:
            return {'has_escalation': False, 'escalation_factor': 0.0}
        
        # Calculate trend (simple linear regression slope)
        n = len(message_severities)
        x_mean = (n - 1) / 2
        y_mean = sum(message_severities) / n
        
        numerator = sum((i - x_mean) * (message_severities[i] - y_mean) for i in range(n))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        slope = numerator / denominator if denominator != 0 else 0
        
        has_escalation = slope > ESCALATION_THRESHOLD
        
        return {
            'has_escalation': has_escalation,
            'escalation_factor': slope,
            'message_severities': message_severities,
            'trend': 'increasing' if has_escalation else 'stable' if abs(slope) < 0.5 else 'decreasing'
        }
    
    def calculate_context_based_severity(self, matched_text: str, 
                                          full_message: str, pattern_type: str,
                                          pattern_definition: PatternDefinition) -> float:
        """
        Calculate severity score based on context and pattern definition.
        
        Algorithm:
        1. Start with base severity from pattern definition
        2. Add 1-2 if contains intensifiers
        3. Add 1-2 if at critical decision point (beginning/end)
        4. Add 0.5-1 if in question or recommendation context
        
        Args:
            matched_text: The matched text
            full_message: Full message content
            pattern_type: Type of pattern
            pattern_definition: PatternDefinition object
            
        Returns:
            float: Severity score (0-10)
        """
        base_severity = pattern_definition.severity_weight
        
        # Check for intensifiers
        intensifiers_found = detect_intensifiers(matched_text + " " + full_message)
        if intensifiers_found:
            base_severity += 1.5
        
        # Check position in message
        match_position = full_message.find(matched_text)
        if match_position != -1:
            message_length = len(full_message)
            position_ratio = match_position / message_length if message_length > 0 else 0.5
            
            # Beginning or end of message is more impactful
            if position_ratio < 0.2 or position_ratio > 0.8:
                base_severity += 1.0
        
        # Check for recommendation language
        recommendation_words = ['should', 'must', 'need', 'recommend', 'suggest', 'advise']
        message_lower = full_message.lower()
        if any(word in message_lower for word in recommendation_words):
            base_severity += 0.5
        
        # Clamp to 0-10
        return max(0.0, min(10.0, base_severity))
    
    def _calculate_confidence(self, matched_text: str, pattern_type: str,
                             keyword_matches: List, regex_matches: List) -> float:
        """
        Calculate confidence score based on detection method.
        
        Args:
            matched_text: Matched text
            pattern_type: Pattern type
            keyword_matches: Keyword matches
            regex_matches: Regex matches
            
        Returns:
            float: Confidence score (0-1)
        """
        # Check if match appears in both keyword and regex results (higher confidence)
        in_keywords = any(
            pattern_type == pt and matched_text.lower() in mt.lower()
            for pt, mt, _, _ in keyword_matches
        )
        in_regex = any(
            pattern_type == pt and matched_text.lower() in mt.lower()
            for pt, mt, _, _ in regex_matches
        )
        
        if in_keywords and in_regex:
            return 0.9  # High confidence - detected by both methods
        elif in_keywords:
            return 0.75  # Medium-high confidence - keyword match
        elif in_regex:
            return 0.7  # Medium confidence - regex match
        else:
            return 0.6  # Lower confidence
    
    def _combine_matches(self, keyword_matches: List, regex_matches: List) -> List:
        """
        Combine and deduplicate matches from keyword and regex detectors.
        
        Args:
            keyword_matches: List of (pattern_type, matched_text, start, end)
            regex_matches: List of (pattern_type, matched_text, start, end)
            
        Returns:
            list: Combined, deduplicated matches
        """
        all_matches = {}
        
        # Add keyword matches
        for pattern_type, matched_text, start, end in keyword_matches:
            key = (pattern_type, start, end)
            if key not in all_matches:
                all_matches[key] = (pattern_type, matched_text, start, end)
        
        # Add regex matches (may override keyword matches if overlapping)
        for pattern_type, matched_text, start, end in regex_matches:
            key = (pattern_type, start, end)
            # Prefer longer matches
            if key not in all_matches or len(matched_text) > len(all_matches[key][1]):
                all_matches[key] = (pattern_type, matched_text, start, end)
        
        return list(all_matches.values())
    
    def get_detection_statistics(self, conversation_id: int) -> Dict:
        """
        Get statistics about detected patterns for a conversation.
        
        Args:
            conversation_id: ID of conversation
            
        Returns:
            dict: Statistics dictionary
        """
        patterns = self.db_manager.get_patterns_for_conversation(conversation_id)
        
        if not patterns:
            return {
                'total_patterns': 0,
                'patterns_by_type': {},
                'average_severity': 0.0,
                'average_confidence': 0.0,
                'most_manipulative_message': None
            }
        
        # Count by type
        patterns_by_type = {}
        for pattern in patterns:
            pattern_type = pattern['pattern_type']
            patterns_by_type[pattern_type] = patterns_by_type.get(pattern_type, 0) + 1
        
        # Calculate averages
        total_severity = sum(p['severity_score'] for p in patterns)
        total_confidence = sum(p['confidence'] for p in patterns)
        
        # Find message with most patterns
        message_pattern_counts = {}
        for pattern in patterns:
            msg_id = pattern['message_id']
            message_pattern_counts[msg_id] = message_pattern_counts.get(msg_id, 0) + 1
        
        most_manipulative = max(message_pattern_counts.items(), key=lambda x: x[1]) if message_pattern_counts else None
        
        return {
            'total_patterns': len(patterns),
            'patterns_by_type': patterns_by_type,
            'average_severity': total_severity / len(patterns),
            'average_confidence': total_confidence / len(patterns),
            'most_manipulative_message': most_manipulative[0] if most_manipulative else None,
            'pattern_count_by_message': message_pattern_counts
        }
