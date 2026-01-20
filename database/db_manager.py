"""
Database Manager for LLM Dark Pattern & Persuasion Detection Tool

This module handles all database operations including:
- Connection management
- Table creation
- CRUD operations for conversations, messages, and patterns
- Pattern definition management
- Analysis session tracking
- Research notes management
"""

import sqlite3
import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages all database operations for the Dark Pattern Detector.
    
    This class provides methods for:
    - Creating and managing database connections
    - Creating tables from schema
    - Inserting, updating, and querying conversations
    - Managing detected patterns
    - Handling pattern definitions
    - Tracking analysis sessions
    - Managing research notes
    """
    
    def __init__(self, db_path: str):
        """
        Initialize the DatabaseManager.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self._create_connection()
        
    def _create_connection(self) -> sqlite3.Connection:
        """
        Create a connection to the SQLite database.
        
        Returns:
            sqlite3.Connection: Database connection object
            
        Raises:
            sqlite3.Error: If connection fails
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Return rows as dictionaries
            logger.info(f"Connected to database: {self.db_path}")
            return self.connection
        except sqlite3.Error as e:
            logger.error(f"Error connecting to database: {e}")
            raise
    
    def create_tables(self) -> bool:
        """
        Create all database tables by executing schema.sql.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
            
            if not os.path.exists(schema_path):
                logger.error(f"Schema file not found: {schema_path}")
                return False
            
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Execute schema (SQLite executes multiple statements)
            cursor = self.connection.cursor()
            cursor.executescript(schema_sql)
            self.connection.commit()
            
            logger.info("Database tables created successfully")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            self.connection.rollback()
            return False
    
    def initialize_pattern_definitions(self) -> bool:
        """
        Initialize pattern definitions from schema.sql.
        Note: Pattern definitions are inserted via schema.sql INSERT statements.
        
        Returns:
            bool: True if successful
        """
        try:
            # Pattern definitions are already in schema.sql
            # This method can be used to verify or update them
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM pattern_definitions")
            count = cursor.fetchone()[0]
            logger.info(f"Pattern definitions initialized: {count} patterns")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error initializing pattern definitions: {e}")
            return False
    
    # ============================================================================
    # CONVERSATION METHODS
    # ============================================================================
    
    def add_conversation(self, title: str, source: str, full_text: str, 
                        messages: List[Dict] = None) -> Optional[int]:
        """
        Add a new conversation to the database.
        
        Args:
            title: Conversation title
            source: LLM source (ChatGPT, Claude, etc.)
            full_text: Full conversation text
            messages: List of message dictionaries with keys: role, content, position, timestamp
            
        Returns:
            int: conversation_id if successful, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            
            # Insert conversation
            cursor.execute("""
                INSERT INTO conversations (title, source, full_text, message_count)
                VALUES (?, ?, ?, ?)
            """, (title, source, full_text, len(messages) if messages else 0))
            
            conversation_id = cursor.lastrowid
            
            # Insert messages if provided
            if messages:
                for msg in messages:
                    self.add_message(
                        conversation_id=conversation_id,
                        role=msg.get('role', 'assistant'),
                        content=msg.get('content', ''),
                        position=msg.get('position', 0),
                        timestamp=msg.get('timestamp')
                    )
            
            self.connection.commit()
            logger.info(f"Added conversation: {title} (ID: {conversation_id})")
            return conversation_id
            
        except sqlite3.Error as e:
            logger.error(f"Error adding conversation: {e}")
            self.connection.rollback()
            return None
    
    def get_conversation(self, conversation_id: int) -> Optional[Dict]:
        """
        Retrieve a conversation by ID.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            dict: Conversation data with messages, or None if not found
        """
        try:
            cursor = self.connection.cursor()
            
            # Get conversation
            cursor.execute("""
                SELECT * FROM conversations WHERE conversation_id = ?
            """, (conversation_id,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            conversation = dict(row)
            
            # Get messages
            cursor.execute("""
                SELECT * FROM messages 
                WHERE conversation_id = ? 
                ORDER BY position
            """, (conversation_id,))
            
            messages = [dict(msg) for msg in cursor.fetchall()]
            conversation['messages'] = messages
            
            return conversation
            
        except sqlite3.Error as e:
            logger.error(f"Error getting conversation: {e}")
            return None
    
    def get_all_conversations(self, source: Optional[str] = None) -> List[Dict]:
        """
        Get all conversations, optionally filtered by source.
        
        Args:
            source: Optional LLM source filter
            
        Returns:
            list: List of conversation dictionaries
        """
        try:
            cursor = self.connection.cursor()
            
            if source:
                cursor.execute("""
                    SELECT * FROM conversations 
                    WHERE source = ? 
                    ORDER BY date_added DESC
                """, (source,))
            else:
                cursor.execute("""
                    SELECT * FROM conversations 
                    ORDER BY date_added DESC
                """)
            
            return [dict(row) for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error getting conversations: {e}")
            return []
    
    def update_conversation_score(self, conversation_id: int, score: float) -> bool:
        """
        Update the total persuasion score for a conversation.
        
        Args:
            conversation_id: ID of the conversation
            score: New total persuasion score
            
        Returns:
            bool: True if successful
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                UPDATE conversations 
                SET total_persuasion_score = ?, analysis_status = 'analyzed'
                WHERE conversation_id = ?
            """, (score, conversation_id))
            
            self.connection.commit()
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error updating conversation score: {e}")
            self.connection.rollback()
            return False
    
    def delete_conversation(self, conversation_id: int) -> bool:
        """
        Delete a conversation and all associated data (CASCADE).
        
        Args:
            conversation_id: ID of the conversation to delete
            
        Returns:
            bool: True if successful
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                DELETE FROM conversations WHERE conversation_id = ?
            """, (conversation_id,))
            
            self.connection.commit()
            logger.info(f"Deleted conversation: {conversation_id}")
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error deleting conversation: {e}")
            self.connection.rollback()
            return False
    
    # ============================================================================
    # MESSAGE METHODS
    # ============================================================================
    
    def add_message(self, conversation_id: int, role: str, content: str, 
                   position: int, timestamp: Optional[str] = None) -> Optional[int]:
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: ID of the parent conversation
            role: 'user' or 'assistant'
            content: Message content
            position: Position in conversation (0-based)
            timestamp: Optional timestamp string
            
        Returns:
            int: message_id if successful, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO messages (conversation_id, role, content, position, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (conversation_id, role, content, position, timestamp))
            
            message_id = cursor.lastrowid
            self.connection.commit()
            return message_id
            
        except sqlite3.Error as e:
            logger.error(f"Error adding message: {e}")
            self.connection.rollback()
            return None
    
    def get_messages_for_conversation(self, conversation_id: int) -> List[Dict]:
        """
        Get all messages for a conversation.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            list: List of message dictionaries
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT * FROM messages 
                WHERE conversation_id = ? 
                ORDER BY position
            """, (conversation_id,))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error getting messages: {e}")
            return []
    
    # ============================================================================
    # PATTERN DETECTION METHODS
    # ============================================================================
    
    def save_detected_pattern(self, message_id: int, pattern_type: str, 
                             matched_text: str, position_start: int, 
                             position_end: int, severity_score: float,
                             confidence: float, context: str = "") -> Optional[int]:
        """
        Save a detected pattern to the database.
        
        Args:
            message_id: ID of the message containing the pattern
            pattern_type: Type of pattern (urgency, social_proof, etc.)
            matched_text: The text that matched the pattern
            position_start: Start position in message
            position_end: End position in message
            severity_score: Severity score (0-10)
            confidence: Confidence score (0-1)
            context: Surrounding context text
            
        Returns:
            int: detection_id if successful, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO detected_patterns 
                (message_id, pattern_type, matched_text, context, 
                 position_start, position_end, severity_score, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (message_id, pattern_type, matched_text, context,
                  position_start, position_end, severity_score, confidence))
            
            detection_id = cursor.lastrowid
            self.connection.commit()
            return detection_id
            
        except sqlite3.Error as e:
            logger.error(f"Error saving detected pattern: {e}")
            self.connection.rollback()
            return None
    
    def get_patterns_for_conversation(self, conversation_id: int) -> List[Dict]:
        """
        Get all detected patterns for a conversation.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            list: List of pattern dictionaries with message info
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT dp.*, m.conversation_id, m.role, m.position as message_position
                FROM detected_patterns dp
                JOIN messages m ON dp.message_id = m.message_id
                WHERE m.conversation_id = ?
                ORDER BY m.position, dp.position_start
            """, (conversation_id,))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error getting patterns: {e}")
            return []
    
    def get_patterns_by_type(self, pattern_type: str, 
                            conversation_id: Optional[int] = None) -> List[Dict]:
        """
        Get patterns filtered by type.
        
        Args:
            pattern_type: Type of pattern to filter
            conversation_id: Optional conversation ID to filter
            
        Returns:
            list: List of pattern dictionaries
        """
        try:
            cursor = self.connection.cursor()
            
            if conversation_id:
                cursor.execute("""
                    SELECT dp.*, m.conversation_id
                    FROM detected_patterns dp
                    JOIN messages m ON dp.message_id = m.message_id
                    WHERE dp.pattern_type = ? AND m.conversation_id = ?
                    ORDER BY dp.detection_date
                """, (pattern_type, conversation_id))
            else:
                cursor.execute("""
                    SELECT * FROM detected_patterns 
                    WHERE pattern_type = ?
                    ORDER BY detection_date
                """, (pattern_type,))
            
            return [dict(row) for row in cursor.fetchall()]
            
        except sqlite3.Error as e:
            logger.error(f"Error getting patterns by type: {e}")
            return []
    
    # ============================================================================
    # PATTERN DEFINITION METHODS
    # ============================================================================
    
    def get_pattern_definitions(self, active_only: bool = True) -> List[Dict]:
        """
        Get all pattern definitions.
        
        Args:
            active_only: If True, only return active patterns
            
        Returns:
            list: List of pattern definition dictionaries
        """
        try:
            cursor = self.connection.cursor()
            
            if active_only:
                cursor.execute("""
                    SELECT * FROM pattern_definitions 
                    WHERE is_active = 1
                    ORDER BY category, pattern_type
                """)
            else:
                cursor.execute("""
                    SELECT * FROM pattern_definitions 
                    ORDER BY category, pattern_type
                """)
            
            definitions = []
            for row in cursor.fetchall():
                def_dict = dict(row)
                # Parse JSON fields
                for json_field in ['examples', 'keywords', 'regex_patterns']:
                    if def_dict[json_field]:
                        try:
                            def_dict[json_field] = json.loads(def_dict[json_field])
                        except json.JSONDecodeError:
                            def_dict[json_field] = []
                definitions.append(def_dict)
            
            return definitions
            
        except sqlite3.Error as e:
            logger.error(f"Error getting pattern definitions: {e}")
            return []
    
    def get_pattern_by_type(self, pattern_type: str) -> Optional[Dict]:
        """
        Get a specific pattern definition by type.
        
        Args:
            pattern_type: Type of pattern
            
        Returns:
            dict: Pattern definition dictionary, or None if not found
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT * FROM pattern_definitions WHERE pattern_type = ?
            """, (pattern_type,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            def_dict = dict(row)
            # Parse JSON fields
            for json_field in ['examples', 'keywords', 'regex_patterns']:
                if def_dict[json_field]:
                    try:
                        def_dict[json_field] = json.loads(def_dict[json_field])
                    except json.JSONDecodeError:
                        def_dict[json_field] = []
            
            return def_dict
            
        except sqlite3.Error as e:
            logger.error(f"Error getting pattern definition: {e}")
            return None
    
    def update_pattern_definition(self, pattern_type: str, **kwargs) -> bool:
        """
        Update a pattern definition.
        
        Args:
            pattern_type: Type of pattern to update
            **kwargs: Fields to update (description, keywords, severity_weight, etc.)
            
        Returns:
            bool: True if successful
        """
        try:
            cursor = self.connection.cursor()
            
            # Build update query dynamically
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in ['examples', 'keywords', 'regex_patterns']:
                    # Convert list to JSON string
                    value = json.dumps(value) if isinstance(value, list) else value
                updates.append(f"{key} = ?")
                values.append(value)
            
            if not updates:
                return False
            
            values.append(pattern_type)
            query = f"UPDATE pattern_definitions SET {', '.join(updates)} WHERE pattern_type = ?"
            
            cursor.execute(query, values)
            self.connection.commit()
            logger.info(f"Updated pattern definition: {pattern_type}")
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error updating pattern definition: {e}")
            self.connection.rollback()
            return False
    
    # ============================================================================
    # ANALYSIS SESSION METHODS
    # ============================================================================
    
    def create_analysis_session(self, conversation_id: int, patterns_found: int,
                               average_severity: float, notes: str = "") -> Optional[int]:
        """
        Create a new analysis session record.
        
        Args:
            conversation_id: ID of analyzed conversation
            patterns_found: Number of patterns detected
            average_severity: Average severity score
            notes: Optional notes about the analysis
            
        Returns:
            int: session_id if successful, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO analysis_sessions 
                (conversation_id, patterns_found, average_severity, notes)
                VALUES (?, ?, ?, ?)
            """, (conversation_id, patterns_found, average_severity, notes))
            
            session_id = cursor.lastrowid
            self.connection.commit()
            return session_id
            
        except sqlite3.Error as e:
            logger.error(f"Error creating analysis session: {e}")
            self.connection.rollback()
            return None
    
    # ============================================================================
    # RESEARCH NOTES METHODS
    # ============================================================================
    
    def add_research_note(self, conversation_id: Optional[int], 
                         note_text: str, tags: List[str] = None,
                         detection_id: Optional[int] = None) -> Optional[int]:
        """
        Add a research note.
        
        Args:
            conversation_id: Optional conversation ID
            note_text: Note content
            tags: Optional list of tags
            detection_id: Optional detection ID to link note to
            
        Returns:
            int: note_id if successful, None otherwise
        """
        try:
            cursor = self.connection.cursor()
            tags_json = json.dumps(tags) if tags else None
            
            cursor.execute("""
                INSERT INTO research_notes 
                (conversation_id, detection_id, note_text, tags)
                VALUES (?, ?, ?, ?)
            """, (conversation_id, detection_id, note_text, tags_json))
            
            note_id = cursor.lastrowid
            self.connection.commit()
            return note_id
            
        except sqlite3.Error as e:
            logger.error(f"Error adding research note: {e}")
            self.connection.rollback()
            return None
    
    # ============================================================================
    # UTILITY METHODS
    # ============================================================================
    
    def execute_query(self, query: str, params: Tuple = ()) -> bool:
        """
        Execute an INSERT, UPDATE, or DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            bool: True if successful
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Error executing query: {e}")
            self.connection.rollback()
            return False
    
    def fetch_all(self, query: str, params: Tuple = ()) -> List[Dict]:
        """
        Fetch multiple rows from a SELECT query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            list: List of row dictionaries
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error fetching data: {e}")
            return []
    
    def fetch_one(self, query: str, params: Tuple = ()) -> Optional[Dict]:
        """
        Fetch a single row from a SELECT query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            dict: Row dictionary, or None if not found
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            logger.error(f"Error fetching data: {e}")
            return None
    
    def close_connection(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def backup_database(self, backup_path: str) -> bool:
        """
        Create a backup of the database.
        
        Args:
            backup_path: Path where backup should be saved
            
        Returns:
            bool: True if successful
        """
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Error backing up database: {e}")
            return False
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close_connection()
