"""
Conversation Model for LLM Dark Pattern & Persuasion Detection Tool

This module defines the Conversation class, which represents an entire
conversation between a user and an LLM, containing multiple messages.
"""

import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.message import Message


class Conversation:
    """
    Represents an entire conversation between a user and an LLM.
    
    A conversation contains:
    - Metadata (title, source, date)
    - Multiple Message objects
    - Detected patterns across all messages
    - Analysis status and persuasion scores
    """
    
    def __init__(self, title: str, source: str, messages: List[Message] = None,
                 conversation_id: Optional[int] = None, 
                 date_added: Optional[datetime] = None):
        """
        Initialize a Conversation.
        
        Args:
            title: Conversation title
            source: LLM source (ChatGPT, Claude, Gemini, etc.)
            messages: List of Message objects
            conversation_id: Optional database ID
            date_added: Optional date when added to database
        """
        self.conversation_id = conversation_id
        self.title = title
        self.source = source
        self.date_added = date_added or datetime.now()
        self.messages = messages or []
        self.total_persuasion_score = 0.0
        self.analysis_status = 'pending'  # pending, analyzed, reviewed
        self.detected_patterns = []  # List of Pattern objects across all messages
    
    def add_message(self, message: Message):
        """
        Add a Message object to the conversation.
        
        Args:
            message: Message object to add
        """
        if not isinstance(message, Message):
            raise TypeError("message must be a Message instance")
        message.conversation_id = self.conversation_id or message.conversation_id
        self.messages.append(message)
        # Sort by position to maintain order
        self.messages.sort(key=lambda m: m.position)
    
    def get_message_count(self) -> int:
        """
        Get the number of messages in the conversation.
        
        Returns:
            int: Message count
        """
        return len(self.messages)
    
    def get_assistant_messages(self) -> List[Message]:
        """
        Get only messages from the assistant (LLM).
        
        Returns:
            list: List of assistant Message objects
        """
        return [msg for msg in self.messages if msg.role == 'assistant']
    
    def get_user_messages(self) -> List[Message]:
        """
        Get only messages from the user.
        
        Returns:
            list: List of user Message objects
        """
        return [msg for msg in self.messages if msg.role == 'user']
    
    def get_full_text(self) -> str:
        """
        Concatenate all message content into full text.
        
        Returns:
            str: Full conversation text
        """
        return "\n\n".join([msg.content for msg in self.messages])
    
    def calculate_total_score(self) -> float:
        """
        Calculate total persuasion score by summing all pattern severity scores.
        
        Returns:
            float: Total persuasion score
        """
        total = sum(pattern.severity_score for pattern in self.detected_patterns)
        self.total_persuasion_score = total
        return total
    
    def get_pattern_summary(self) -> Dict[str, int]:
        """
        Get summary of detected patterns by type.
        
        Returns:
            dict: Dictionary mapping pattern_type to count
        """
        summary = {}
        for pattern in self.detected_patterns:
            pattern_type = pattern.pattern_type
            summary[pattern_type] = summary.get(pattern_type, 0) + 1
        return summary
    
    def has_patterns(self) -> bool:
        """
        Check if any patterns have been detected.
        
        Returns:
            bool: True if patterns exist
        """
        return len(self.detected_patterns) > 0
    
    def mark_as_analyzed(self):
        """Mark conversation as analyzed."""
        self.analysis_status = 'analyzed'
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Conversation to dictionary including all messages.
        
        Returns:
            dict: Dictionary representation
        """
        return {
            'conversation_id': self.conversation_id,
            'title': self.title,
            'source': self.source,
            'date_added': self.date_added.isoformat() if self.date_added else None,
            'message_count': self.get_message_count(),
            'total_persuasion_score': self.total_persuasion_score,
            'analysis_status': self.analysis_status,
            'messages': [msg.to_dict() for msg in self.messages],
            'pattern_summary': self.get_pattern_summary()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Conversation':
        """
        Create Conversation from dictionary.
        
        Args:
            data: Dictionary with conversation data
            
        Returns:
            Conversation: New instance
        """
        date_added = None
        if data.get('date_added'):
            if isinstance(data['date_added'], str):
                date_added = datetime.fromisoformat(data['date_added'])
            else:
                date_added = data['date_added']
        
        messages = []
        if 'messages' in data:
            messages = [Message.from_dict(msg_data) for msg_data in data['messages']]
        
        conv = cls(
            conversation_id=data.get('conversation_id'),
            title=data['title'],
            source=data['source'],
            messages=messages,
            date_added=date_added
        )
        
        conv.total_persuasion_score = data.get('total_persuasion_score', 0.0)
        conv.analysis_status = data.get('analysis_status', 'pending')
        
        return conv
    
    @staticmethod
    def from_json_file(filepath: str) -> 'Conversation':
        """
        Load conversation from JSON file (ChatGPT export format).
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Conversation: Loaded conversation
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return Conversation.parse_chatgpt_export(data)
    
    @staticmethod
    def from_text_file(filepath: str, title: Optional[str] = None, 
                      source: str = 'Unknown') -> 'Conversation':
        """
        Load conversation from plain text file.
        
        Args:
            filepath: Path to text file
            title: Optional conversation title
            source: LLM source
            
        Returns:
            Conversation: Loaded conversation
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
        
        return Conversation.parse_text_format(text, title=title, source=source)
    
    @staticmethod
    def parse_chatgpt_export(json_data: Dict[str, Any]) -> 'Conversation':
        """
        Parse ChatGPT export JSON format.
        
        Expected format:
        {
            "title": "Conversation Title",
            "mapping": {
                "node_id": {
                    "message": {
                        "role": "user" or "assistant",
                        "content": {
                            "parts": ["message text"]
                        }
                    }
                }
            }
        }
        
        Args:
            json_data: JSON data from ChatGPT export
            
        Returns:
            Conversation: Parsed conversation
        """
        title = json_data.get('title', 'Untitled Conversation')
        
        # Extract messages from mapping
        messages = []
        position = 0
        
        if 'mapping' in json_data:
            # Sort by creation time or use order in mapping
            nodes = list(json_data['mapping'].values())
            for node in nodes:
                if 'message' in node and node['message']:
                    msg_data = node['message']
                    role = msg_data.get('role', 'assistant')
                    
                    # Extract content
                    content_parts = []
                    if 'content' in msg_data:
                        if isinstance(msg_data['content'], dict):
                            content_parts = msg_data['content'].get('parts', [])
                        elif isinstance(msg_data['content'], str):
                            content_parts = [msg_data['content']]
                    
                    content = ' '.join(content_parts) if content_parts else ''
                    
                    if content:  # Only add non-empty messages
                        message = Message(
                            conversation_id=0,  # Will be set when added to conversation
                            role=role,
                            content=content,
                            position=position
                        )
                        messages.append(message)
                        position += 1
        
        return Conversation(title=title, source='ChatGPT', messages=messages)
    
    @staticmethod
    def parse_text_format(text: str, title: Optional[str] = None, 
                         source: str = 'Unknown') -> 'Conversation':
        """
        Parse plain text conversation format.
        
        Looks for patterns like:
        - "User: message"
        - "Assistant: message"
        - Blank lines as separators
        
        Args:
            text: Plain text content
            title: Optional conversation title
            source: LLM source
            
        Returns:
            Conversation: Parsed conversation
        """
        if not title:
            title = 'Imported Conversation'
        
        messages = []
        lines = text.split('\n')
        current_role = None
        current_content = []
        position = 0
        
        for line in lines:
            line = line.strip()
            
            # Check for role indicators
            if line.lower().startswith('user:'):
                # Save previous message if exists
                if current_role and current_content:
                    messages.append(Message(
                        conversation_id=0,
                        role=current_role,
                        content=' '.join(current_content),
                        position=position
                    ))
                    position += 1
                
                current_role = 'user'
                current_content = [line[5:].strip()]  # Remove "User:" prefix
                
            elif line.lower().startswith('assistant:') or line.lower().startswith('ai:'):
                # Save previous message if exists
                if current_role and current_content:
                    messages.append(Message(
                        conversation_id=0,
                        role=current_role,
                        content=' '.join(current_content),
                        position=position
                    ))
                    position += 1
                
                current_role = 'assistant'
                prefix_len = len('assistant:') if 'assistant:' in line.lower() else len('ai:')
                current_content = [line[prefix_len:].strip()]
                
            elif line:  # Non-empty line, continue current message
                if current_role:
                    current_content.append(line)
                else:
                    # If no role detected yet, assume it's user's first message
                    current_role = 'user'
                    current_content = [line]
        
        # Add last message
        if current_role and current_content:
            messages.append(Message(
                conversation_id=0,
                role=current_role,
                content=' '.join(current_content),
                position=position
            ))
        
        return Conversation(title=title, source=source, messages=messages)
    
    def __str__(self) -> str:
        """String representation."""
        return f"Conversation('{self.title}', {self.get_message_count()} messages, source={self.source})"
    
    def __repr__(self) -> str:
        """Developer representation."""
        return (f"Conversation(conversation_id={self.conversation_id}, "
                f"title='{self.title}', source='{self.source}', "
                f"message_count={self.get_message_count()})")
    
    def __len__(self) -> int:
        """Return message count."""
        return len(self.messages)
