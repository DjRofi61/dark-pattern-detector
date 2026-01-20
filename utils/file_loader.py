"""
File Loading Utilities for LLM Dark Pattern & Persuasion Detection Tool

This module provides functions for loading conversations from various
file formats (JSON, TXT) and parsing different LLM export formats.
"""

import json
import os
from typing import List, Optional, Dict
from database.db_manager import DatabaseManager
from models.conversation import Conversation
from models.message import Message
from utils.validators import validate_file_format


class FileLoader:
    """
    Handles loading conversations from files.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize FileLoader.
        
        Args:
            db_manager: DatabaseManager instance
        """
        self.db_manager = db_manager
    
    def load_chatgpt_export(self, json_filepath: str) -> List[Conversation]:
        """
        Load conversations from ChatGPT export JSON format.
        
        Args:
            json_filepath: Path to JSON file
            
        Returns:
            list: List of Conversation objects
        """
        validate_file_format(json_filepath, ['.json'])
        
        with open(json_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conversations = []
        
        # ChatGPT export can be a single conversation or list
        if isinstance(data, list):
            for conv_data in data:
                conv = Conversation.parse_chatgpt_export(conv_data)
                conversations.append(conv)
        elif isinstance(data, dict):
            # Single conversation
            conv = Conversation.parse_chatgpt_export(data)
            conversations.append(conv)
        
        # Save to database
        for conv in conversations:
            messages_data = [msg.to_dict() for msg in conv.messages]
            conv_id = self.db_manager.add_conversation(
                title=conv.title,
                source=conv.source,
                full_text=conv.get_full_text(),
                messages=messages_data
            )
            conv.conversation_id = conv_id
        
        return conversations
    
    def load_text_file(self, txt_filepath: str, title: Optional[str] = None,
                      source: str = 'Unknown') -> Conversation:
        """
        Load conversation from plain text file.
        
        Args:
            txt_filepath: Path to text file
            title: Optional conversation title
            source: LLM source
            
        Returns:
            Conversation: Loaded conversation
        """
        validate_file_format(txt_filepath, ['.txt'])
        
        with open(txt_filepath, 'r', encoding='utf-8') as f:
            text = f.read()
        
        if not title:
            title = os.path.basename(txt_filepath).replace('.txt', '')
        
        conv = Conversation.parse_text_format(text, title=title, source=source)
        
        # Save to database
        messages_data = [msg.to_dict() for msg in conv.messages]
        conv_id = self.db_manager.add_conversation(
            title=conv.title,
            source=conv.source,
            full_text=conv.get_full_text(),
            messages=messages_data
        )
        conv.conversation_id = conv_id
        
        return conv
    
    def load_json_conversation(self, json_filepath: str) -> Conversation:
        """
        Load conversation from generic JSON format.
        
        Args:
            json_filepath: Path to JSON file
            
        Returns:
            Conversation: Loaded conversation
        """
        validate_file_format(json_filepath, ['.json'])
        
        with open(json_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Try to parse as Conversation dict
        if 'title' in data and 'messages' in data:
            conv = Conversation.from_dict(data)
        else:
            # Try ChatGPT format
            conv = Conversation.parse_chatgpt_export(data)
        
        # Save to database
        messages_data = [msg.to_dict() for msg in conv.messages]
        conv_id = self.db_manager.add_conversation(
            title=conv.title,
            source=conv.source,
            full_text=conv.get_full_text(),
            messages=messages_data
        )
        conv.conversation_id = conv_id
        
        return conv
    
    def load_directory(self, directory_path: str, 
                      file_type: str = 'all') -> List[Conversation]:
        """
        Load all conversations from a directory.
        
        Args:
            directory_path: Path to directory
            file_type: 'all', 'json', or 'txt'
            
        Returns:
            list: List of Conversation objects
        """
        conversations = []
        
        if not os.path.isdir(directory_path):
            return conversations
        
        files = os.listdir(directory_path)
        
        for filename in files:
            filepath = os.path.join(directory_path, filename)
            
            if file_type == 'json' and not filename.endswith('.json'):
                continue
            if file_type == 'txt' and not filename.endswith('.txt'):
                continue
            
            try:
                if filename.endswith('.json'):
                    convs = self.load_chatgpt_export(filepath)
                    conversations.extend(convs)
                elif filename.endswith('.txt'):
                    conv = self.load_text_file(filepath)
                    conversations.append(conv)
            except Exception as e:
                print(f"Error loading {filename}: {e}")
                continue
        
        return conversations
