"""
Validation Utilities for LLM Dark Pattern & Persuasion Detection Tool

This module provides validation functions for inputs, file formats, and data integrity.
"""

import os
import json
from typing import List, Optional
from config import VALID_SOURCES, PATTERN_CATEGORIES


class InvalidSourceError(Exception):
    """Raised when an invalid LLM source is provided."""
    pass


class InvalidPatternTypeError(Exception):
    """Raised when an invalid pattern type is provided."""
    pass


class InvalidScoreError(Exception):
    """Raised when an invalid score is provided."""
    pass


class InvalidFileFormatError(Exception):
    """Raised when an invalid file format is provided."""
    pass


def validate_conversation_source(source: str) -> bool:
    """
    Check if source is a valid LLM name.
    
    Args:
        source: LLM source name
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidSourceError: If source is invalid
    """
    if not source:
        raise InvalidSourceError("Source cannot be empty")
    
    # Case-insensitive check
    source_lower = source.lower()
    valid_lower = [s.lower() for s in VALID_SOURCES]
    
    if source_lower not in valid_lower and source_lower != 'other':
        raise InvalidSourceError(
            f"Invalid source: {source}. Valid sources: {', '.join(VALID_SOURCES)}"
        )
    
    return True


def validate_pattern_type(pattern_type: str, valid_types: Optional[List[str]] = None) -> bool:
    """
    Ensure pattern type is in defined categories.
    
    Args:
        pattern_type: Pattern type to validate
        valid_types: Optional list of valid types (defaults to PATTERN_CATEGORIES)
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidPatternTypeError: If pattern type is invalid
    """
    if not pattern_type:
        raise InvalidPatternTypeError("Pattern type cannot be empty")
    
    if valid_types is None:
        valid_types = PATTERN_CATEGORIES
    
    if pattern_type not in valid_types:
        raise InvalidPatternTypeError(
            f"Invalid pattern type: {pattern_type}. Valid types: {', '.join(valid_types)}"
        )
    
    return True


def validate_severity_score(score: float) -> bool:
    """
    Ensure severity score is in valid range (0-10).
    
    Args:
        score: Severity score to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidScoreError: If score is out of range
    """
    if not isinstance(score, (int, float)):
        raise InvalidScoreError(f"Severity score must be a number, got {type(score)}")
    
    if score < 0 or score > 10:
        raise InvalidScoreError(f"Severity score must be between 0 and 10, got {score}")
    
    return True


def validate_confidence_score(confidence: float) -> bool:
    """
    Ensure confidence score is in valid range (0-1).
    
    Args:
        confidence: Confidence score to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidScoreError: If confidence is out of range
    """
    if not isinstance(confidence, (int, float)):
        raise InvalidScoreError(f"Confidence score must be a number, got {type(confidence)}")
    
    if confidence < 0 or confidence > 1:
        raise InvalidScoreError(f"Confidence score must be between 0 and 1, got {confidence}")
    
    return True


def validate_message_role(role: str) -> bool:
    """
    Ensure role is 'user' or 'assistant'.
    
    Args:
        role: Message role to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        ValueError: If role is invalid
    """
    role_lower = role.lower()
    valid_roles = ['user', 'assistant']
    
    if role_lower not in valid_roles:
        # Try to normalize
        if role_lower in ['human', 'person']:
            return True
        elif role_lower in ['ai', 'bot', 'llm', 'model']:
            return True
        else:
            raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")
    
    return True


def sanitize_input(text: str) -> str:
    """
    Remove potentially harmful characters and prevent SQL injection.
    
    Note: This is a basic sanitization. For production, use parameterized queries
    (which this project does via the database manager).
    
    Args:
        text: Input text to sanitize
        
    Returns:
        str: Sanitized text
    """
    if not text:
        return ""
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Remove SQL comment patterns (basic protection)
    text = text.replace('--', '')
    text = text.replace('/*', '')
    text = text.replace('*/', '')
    
    # Remove semicolons that might be used for SQL injection
    # (Note: This is basic - parameterized queries are the real protection)
    # text = text.replace(';', '')  # Commented out as it might be needed in text
    
    return text


def validate_file_format(filepath: str, allowed_extensions: List[str] = None) -> bool:
    """
    Check if file format is valid.
    
    Args:
        filepath: Path to file
        allowed_extensions: List of allowed extensions (default: ['.txt', '.json'])
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidFileFormatError: If file format is invalid or file doesn't exist
    """
    if allowed_extensions is None:
        allowed_extensions = ['.txt', '.json']
    
    if not os.path.exists(filepath):
        raise InvalidFileFormatError(f"File does not exist: {filepath}")
    
    _, ext = os.path.splitext(filepath)
    ext_lower = ext.lower()
    
    if ext_lower not in allowed_extensions:
        raise InvalidFileFormatError(
            f"Invalid file format: {ext}. Allowed formats: {', '.join(allowed_extensions)}"
        )
    
    return True


def validate_date_format(date_string: str, format: str = '%Y-%m-%d %H:%M:%S') -> bool:
    """
    Validate date string format.
    
    Args:
        date_string: Date string to validate
        format: Expected format (default: ISO format)
        
    Returns:
        bool: True if valid
        
    Raises:
        ValueError: If date format is invalid
    """
    from datetime import datetime
    
    try:
        datetime.strptime(date_string, format)
        return True
    except ValueError:
        # Try ISO format
        try:
            datetime.fromisoformat(date_string)
            return True
        except ValueError:
            raise ValueError(f"Invalid date format: {date_string}. Expected format: {format}")


def validate_json_structure(data: dict, required_fields: List[str]) -> bool:
    """
    Validate that JSON data contains required fields.
    
    Args:
        data: JSON data dictionary
        required_fields: List of required field names
        
    Returns:
        bool: True if all required fields present
        
    Raises:
        ValueError: If required fields are missing
    """
    missing = [field for field in required_fields if field not in data]
    
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
    
    return True
