"""
Message Model for LLM Dark Pattern & Persuasion Detection Tool

This module defines the Message class, which represents an individual message
within a conversation (either from the user or the LLM assistant).
"""

import re
from typing import List, Optional, Dict, Any
from datetime import datetime
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

# Download NLTK data if not already present
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)


class Message:
    """
    Represents a single message in a conversation.
    
    A message can be from either:
    - 'user': The human user's message
    - 'assistant': The LLM's response
    
    Messages contain the actual text content and can have detected patterns.
    """
    
    def __init__(self, conversation_id: int, role: str, content: str, 
                 position: int, timestamp: Optional[datetime] = None, 
                 message_id: Optional[int] = None):
        """
        Initialize a Message.
        
        Args:
            conversation_id: ID of the parent conversation
            role: 'user' or 'assistant'
            content: The actual message text
            position: Order in conversation (0-based)
            timestamp: Optional timestamp
            message_id: Optional database ID
        """
        self.message_id = message_id
        self.conversation_id = conversation_id
        self.role = self.validate_role(role)
        self.content = content
        self.position = position
        self.timestamp = timestamp
        self.detected_patterns = []  # List of Pattern objects
    
    def validate_role(self, role: str) -> str:
        """
        Validate and normalize the role.
        
        Args:
            role: Role to validate
            
        Returns:
            str: Validated role ('user' or 'assistant')
            
        Raises:
            ValueError: If role is invalid
        """
        role_lower = role.lower()
        if role_lower in ['user', 'assistant']:
            return role_lower
        elif role_lower in ['human', 'person']:
            return 'user'
        elif role_lower in ['ai', 'bot', 'llm', 'model']:
            return 'assistant'
        else:
            raise ValueError(f"Invalid role: {role}. Must be 'user' or 'assistant'")
    
    def get_word_count(self) -> int:
        """
        Count the number of words in the message.
        
        Returns:
            int: Word count
        """
        words = word_tokenize(self.content)
        return len([w for w in words if w.isalnum()])
    
    def get_sentence_count(self) -> int:
        """
        Count the number of sentences in the message.
        
        Returns:
            int: Sentence count
        """
        sentences = sent_tokenize(self.content)
        return len(sentences)
    
    def contains_question(self) -> bool:
        """
        Check if the message contains questions.
        
        Returns:
            bool: True if message contains question marks or question words
        """
        if '?' in self.content:
            return True
        
        question_words = ['what', 'when', 'where', 'who', 'why', 'how', 
                         'which', 'whose', 'whom', 'can', 'could', 'should', 
                         'would', 'will', 'is', 'are', 'do', 'does', 'did']
        content_lower = self.content.lower()
        for qw in question_words:
            if re.search(rf'\b{qw}\b', content_lower):
                return True
        return False
    
    def extract_keywords(self, max_keywords: int = 10) -> List[str]:
        """
        Extract important keywords from the message using simple frequency.
        
        Args:
            max_keywords: Maximum number of keywords to return
            
        Returns:
            list: List of keyword strings
        """
        try:
            from nltk.corpus import stopwords
            try:
                stop_words = set(stopwords.words('english'))
            except LookupError:
                nltk.download('stopwords', quiet=True)
                stop_words = set(stopwords.words('english'))
        except:
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 
                         'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 
                         'was', 'were', 'be', 'been', 'have', 'has', 'had'}
        
        words = word_tokenize(self.content.lower())
        # Filter out stopwords and punctuation
        keywords = [w for w in words if w.isalnum() and w not in stop_words and len(w) > 2]
        
        # Simple frequency-based selection
        from collections import Counter
        word_freq = Counter(keywords)
        top_keywords = [word for word, count in word_freq.most_common(max_keywords)]
        
        return top_keywords
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Message to dictionary.
        
        Returns:
            dict: Dictionary representation
        """
        return {
            'message_id': self.message_id,
            'conversation_id': self.conversation_id,
            'role': self.role,
            'content': self.content,
            'position': self.position,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'word_count': self.get_word_count(),
            'sentence_count': self.get_sentence_count(),
            'contains_question': self.contains_question()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """
        Create Message from dictionary.
        
        Args:
            data: Dictionary with message data
            
        Returns:
            Message: New instance
        """
        timestamp = None
        if data.get('timestamp'):
            if isinstance(data['timestamp'], str):
                timestamp = datetime.fromisoformat(data['timestamp'])
            else:
                timestamp = data['timestamp']
        
        return cls(
            message_id=data.get('message_id'),
            conversation_id=data['conversation_id'],
            role=data['role'],
            content=data['content'],
            position=data['position'],
            timestamp=timestamp
        )
    
    def __str__(self) -> str:
        """String representation."""
        role_label = "User" if self.role == 'user' else "Assistant"
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"Message({role_label}, pos={self.position}): {content_preview}"
    
    def __repr__(self) -> str:
        """Developer representation."""
        return (f"Message(message_id={self.message_id}, conversation_id={self.conversation_id}, "
                f"role='{self.role}', position={self.position})")
    
    def __len__(self) -> int:
        """Return length of content."""
        return len(self.content)
