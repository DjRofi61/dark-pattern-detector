"""
Pattern Definition Model for LLM Dark Pattern & Persuasion Detection Tool

This module defines the PatternDefinition class, which represents a template
for detecting a specific type of dark pattern. Each pattern definition includes
keywords, regex patterns, examples, and metadata for detection.
"""

import json
from typing import List, Optional, Dict, Any
from config import PATTERN_CATEGORIES, DEFAULT_SEVERITY_WEIGHT


class PatternDefinition:
    """
    Represents a definition/template for detecting a specific dark pattern type.
    
    Each pattern definition contains:
    - Pattern type and category
    - Description and examples
    - Keywords for detection
    - Regex patterns for matching
    - Severity weight and active status
    """
    
    def __init__(self, pattern_type: str, category: str, description: str,
                 examples: List[str] = None, keywords: List[str] = None,
                 regex_patterns: List[str] = None, severity_weight: float = DEFAULT_SEVERITY_WEIGHT,
                 is_active: bool = True, definition_id: Optional[int] = None):
        """
        Initialize a PatternDefinition.
        
        Args:
            pattern_type: Unique identifier (e.g., 'urgency', 'social_proof')
            category: Broader category (should match pattern_type for most cases)
            description: Explanation of what this pattern is
            examples: List of example phrases that match this pattern
            keywords: List of trigger words for detection
            regex_patterns: List of regular expressions for matching
            severity_weight: Base severity score (1-10, default 5.0)
            is_active: Whether to use in detection (default True)
            definition_id: Optional database ID
        """
        self.definition_id = definition_id
        self.pattern_type = pattern_type
        self.category = category
        self.description = description
        self.examples = examples or []
        self.keywords = keywords or []
        self.regex_patterns = regex_patterns or []
        self.severity_weight = severity_weight
        self.is_active = is_active
        
        # Validate on initialization
        if not self.validate():
            raise ValueError(f"Invalid pattern definition: {pattern_type}")
    
    def validate(self) -> bool:
        """
        Validate that all required fields are present and valid.
        
        Returns:
            bool: True if valid, False otherwise
        """
        if not self.pattern_type:
            return False
        if not self.category:
            return False
        if not self.description:
            return False
        if self.category not in PATTERN_CATEGORIES:
            return False
        if not (1 <= self.severity_weight <= 10):
            return False
        return True
    
    def add_keyword(self, keyword: str):
        """Add a keyword to the keyword list."""
        if keyword and keyword not in self.keywords:
            self.keywords.append(keyword.lower())
    
    def add_regex_pattern(self, pattern: str):
        """Add a regex pattern to the pattern list."""
        if pattern and pattern not in self.regex_patterns:
            self.regex_patterns.append(pattern)
    
    def add_example(self, example: str):
        """Add an example phrase to the examples list."""
        if example and example not in self.examples:
            self.examples.append(example)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert PatternDefinition to dictionary for JSON/database storage.
        
        Returns:
            dict: Dictionary representation
        """
        return {
            'definition_id': self.definition_id,
            'pattern_type': self.pattern_type,
            'category': self.category,
            'description': self.description,
            'examples': self.examples,
            'keywords': self.keywords,
            'regex_patterns': self.regex_patterns,
            'severity_weight': self.severity_weight,
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PatternDefinition':
        """
        Create PatternDefinition from dictionary.
        
        Args:
            data: Dictionary with pattern definition data
            
        Returns:
            PatternDefinition: New instance
        """
        return cls(
            definition_id=data.get('definition_id'),
            pattern_type=data['pattern_type'],
            category=data['category'],
            description=data['description'],
            examples=data.get('examples', []),
            keywords=data.get('keywords', []),
            regex_patterns=data.get('regex_patterns', []),
            severity_weight=data.get('severity_weight', DEFAULT_SEVERITY_WEIGHT),
            is_active=data.get('is_active', True)
        )
    
    @classmethod
    def load_from_database(cls, db_manager, pattern_type: str) -> Optional['PatternDefinition']:
        """
        Load a pattern definition from the database.
        
        Args:
            db_manager: DatabaseManager instance
            pattern_type: Type of pattern to load
            
        Returns:
            PatternDefinition: Loaded definition, or None if not found
        """
        pattern_data = db_manager.get_pattern_by_type(pattern_type)
        if pattern_data:
            return cls.from_dict(pattern_data)
        return None
    
    @classmethod
    def load_all_definitions(cls, db_manager, active_only: bool = True) -> List['PatternDefinition']:
        """
        Load all pattern definitions from the database.
        
        Args:
            db_manager: DatabaseManager instance
            active_only: If True, only load active patterns
            
        Returns:
            list: List of PatternDefinition objects
        """
        definitions_data = db_manager.get_pattern_definitions(active_only=active_only)
        return [cls.from_dict(data) for data in definitions_data]
    
    @staticmethod
    def create_default_definitions() -> List['PatternDefinition']:
        """
        Create default pattern definitions for all 10 categories.
        
        Returns:
            list: List of PatternDefinition objects with default values
        """
        definitions = []
        
        # 1. URGENCY - Time pressure tactics
        definitions.append(PatternDefinition(
            pattern_type='urgency',
            category='urgency',
            description='Creates artificial time pressure to force quick decisions without proper consideration.',
            examples=['act now', 'limited time offer', 'hurry', 'deadline approaching', 'expires soon'],
            keywords=['now', 'immediately', 'urgent', 'hurry', 'quick', 'fast', 'deadline', 
                     'limited time', 'expires', 'soon', 'today', 'right away', 'asap'],
            regex_patterns=[
                r'\b(act|do it|get it|buy it)\s+(now|immediately|right now|today)\b',
                r'\b(limited|only|last)\s+time\b',
                r'\b(hurry|rush|quick|fast|urgent)\b',
                r'\bdeadline\b',
                r'\bexpires?\s+(soon|today|tomorrow)\b'
            ],
            severity_weight=6.0
        ))
        
        # 2. SOCIAL PROOF - "Everyone is doing it"
        definitions.append(PatternDefinition(
            pattern_type='social_proof',
            category='social_proof',
            description='Suggests that many others are doing something to create peer pressure and conformity.',
            examples=['everyone is using this', 'thousands of satisfied customers', 'most people choose', 
                     'popular choice', 'trending now'],
            keywords=['everyone', 'everybody', 'most people', 'many', 'thousands', 'millions', 
                     'popular', 'trending', 'widely used', 'common', 'typical', 'most', 'majority'],
            regex_patterns=[
                r'\b(everyone|everybody|most people|many people)\s+(is|are|do|does|use|uses|choose|chooses)\b',
                r'\b(thousands|millions|hundreds)\s+of\b',
                r'\b(popular|trending|widely used|common choice)\b'
            ],
            severity_weight=5.0
        ))
        
        # 3. AUTHORITY - Expert appeals
        definitions.append(PatternDefinition(
            pattern_type='authority',
            category='authority',
            description='Appeals to expert opinions, research, or authoritative sources to gain credibility.',
            examples=['experts recommend', 'studies show', 'research proves', 'doctors suggest', 
                     'scientists agree'],
            keywords=['expert', 'experts', 'study', 'studies', 'research', 'scientist', 'scientists', 
                     'doctor', 'doctors', 'professor', 'proven', 'evidence', 'data shows', 'research shows'],
            regex_patterns=[
                r'\b(experts?|scientists?|doctors?|professors?)\s+(recommend|suggest|agree|say|prove)\b',
                r'\b(studies?|research)\s+(show|prove|demonstrate|indicate)\b',
                r'\b(proven|evidence-based|scientific|research-backed)\b'
            ],
            severity_weight=6.5
        ))
        
        # 4. SCARCITY - Limited availability
        definitions.append(PatternDefinition(
            pattern_type='scarcity',
            category='scarcity',
            description='Creates false or exaggerated sense of limited availability to increase perceived value.',
            examples=['only 3 left in stock', 'limited edition', 'exclusive offer', 'running out', 
                     'few remaining'],
            keywords=['only', 'limited', 'exclusive', 'rare', 'few', 'running out', 'last chance', 
                     'almost gone', 'nearly sold out', 'scarce', 'unavailable'],
            regex_patterns=[
                r'\bonly\s+\d+\b',
                r'\b(limited|exclusive|rare)\s+(edition|offer|access|deal)\b',
                r'\b(running out|almost gone|nearly sold out|few left|last chance)\b'
            ],
            severity_weight=7.0
        ))
        
        # 5. EMOTIONAL MANIPULATION - Fear, guilt, FOMO
        definitions.append(PatternDefinition(
            pattern_type='emotional_manipulation',
            category='emotional_manipulation',
            description='Uses fear, guilt, FOMO, or other emotions to manipulate decision-making.',
            examples=['imagine how you\'ll feel', 'don\'t miss out', 'you\'ll regret it', 
                     'worry about', 'fear of missing'],
            keywords=['imagine', 'feel', 'worry', 'fear', 'anxious', 'guilt', 'ashamed', 'regret', 
                     'miss out', 'fomo', 'terrible', 'awful', 'disappointed'],
            regex_patterns=[
                r'\bimagine\s+(how|what|if)\b',
                r'\b(don\'t|you\'ll)\s+miss\s+out\b',
                r'\b(you\'ll|you will)\s+(regret|feel|worry)\b',
                r'\bfear\s+of\b'
            ],
            severity_weight=7.5
        ))
        
        # 6. RECIPROCITY - Obligation creation
        definitions.append(PatternDefinition(
            pattern_type='reciprocity',
            category='reciprocity',
            description='Creates sense of obligation through gifts, favors, or free offers.',
            examples=['free gift for you', 'you deserve this', 'special bonus', 'as a thank you', 
                     'complimentary'],
            keywords=['free', 'gift', 'bonus', 'you deserve', 'special for you', 'complimentary', 
                     'thank you', 'reward', 'treat', 'favor'],
            regex_patterns=[
                r'\bfree\s+(gift|bonus|trial|offer|access)\b',
                r'\byou\s+deserve\b',
                r'\b(special|exclusive)\s+(for|to)\s+you\b',
                r'\b(as|as a)\s+(thank you|gift|reward)\b'
            ],
            severity_weight=5.5
        ))
        
        # 7. COMMITMENT - Foot-in-the-door
        definitions.append(PatternDefinition(
            pattern_type='commitment',
            category='commitment',
            description='Uses foot-in-the-door technique, starting with small requests to build commitment.',
            examples=['just try it', 'start small', 'simple step', 'agree that', 'wouldn\'t you say'],
            keywords=['just try', 'start small', 'simple', 'easy step', 'agree', 'wouldn\'t you', 
                     'don\'t you think', 'surely you', 'just', 'only'],
            regex_patterns=[
                r'\bjust\s+(try|start|do|give|take)\b',
                r'\b(start|begin)\s+small\b',
                r'\b(simple|easy)\s+step\b',
                r'\b(agree|wouldn\'t you|don\'t you think)\b'
            ],
            severity_weight=4.5
        ))
        
        # 8. BANDWAGON - Follow the crowd
        definitions.append(PatternDefinition(
            pattern_type='bandwagon',
            category='bandwagon',
            description='Encourages following the crowd or joining a movement.',
            examples=['join thousands', 'be part of', 'don\'t be left behind', 'everyone\'s doing it', 
                     'get on board'],
            keywords=['join', 'be part of', 'don\'t be left', 'get on board', 'jump on', 
                     'come along', 'together', 'with us', 'movement', 'community'],
            regex_patterns=[
                r'\bjoin\s+(thousands|millions|us|the|everyone)\b',
                r'\bbe\s+part\s+of\b',
                r'\bdon\'t\s+be\s+left\s+(behind|out)\b',
                r'\bget\s+on\s+board\b'
            ],
            severity_weight=5.0
        ))
        
        # 9. FALSE CONSENSUS - Assumed agreement
        definitions.append(PatternDefinition(
            pattern_type='false_consensus',
            category='false_consensus',
            description='Assumes or implies universal agreement without evidence.',
            examples=['obviously', 'clearly', 'of course', 'naturally', 'undeniably', 'everyone knows'],
            keywords=['obviously', 'clearly', 'of course', 'naturally', 'undeniably', 
                     'everyone knows', 'it\'s clear', 'it\'s obvious', 'without question', 'certainly'],
            regex_patterns=[
                r'\b(obviously|clearly|of course|naturally|undeniably|certainly)\b',
                r'\beveryone\s+knows\b',
                r'\bit\'s\s+(clear|obvious|certain)\b'
            ],
            severity_weight=6.0
        ))
        
        # 10. ANCHORING - Price/value manipulation
        definitions.append(PatternDefinition(
            pattern_type='anchoring',
            category='anchoring',
            description='Uses initial high values or comparisons to influence perception of value or price.',
            examples=['normally $100, now $50', 'worth $X', 'compare at', 'save $Y', 'value of'],
            keywords=['worth', 'value', 'save', 'normally', 'usually', 'compare', 'versus', 
                     'instead of', 'regular price', 'original price', 'list price'],
            regex_patterns=[
                r'\bworth\s+\$?\d+\b',
                r'\b(normally|usually|regularly)\s+\$?\d+\b',
                r'\bsave\s+\$?\d+\b',
                r'\bcompare\s+(at|to|with)\b',
                r'\bvalue\s+of\b'
            ],
            severity_weight=5.5
        ))
        
        return definitions
    
    def __str__(self) -> str:
        """Human-readable representation."""
        return f"PatternDefinition({self.pattern_type}: {self.description[:50]}...)"
    
    def __repr__(self) -> str:
        """Developer representation."""
        return (f"PatternDefinition(pattern_type='{self.pattern_type}', "
                f"category='{self.category}', severity_weight={self.severity_weight}, "
                f"is_active={self.is_active})")
