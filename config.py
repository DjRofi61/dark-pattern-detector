"""
Configuration file for LLM Dark Pattern & Persuasion Detection Tool

This module contains all configuration constants, pattern categories,
severity levels, and other settings used throughout the application.
"""

import os

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Database file path
DATABASE_PATH = 'database/dark_patterns.db'

# Database backup directory
BACKUP_DIR = 'database/backups'

# ============================================================================
# PATTERN CATEGORIES
# ============================================================================

# List of all dark pattern categories that can be detected
PATTERN_CATEGORIES = [
    'urgency',              # Time pressure tactics ("act now", "limited time")
    'social_proof',         # "Everyone is doing it" appeals
    'authority',            # Expert appeals ("studies show", "experts recommend")
    'scarcity',             # Limited availability ("only 3 left", "exclusive")
    'emotional_manipulation',  # Fear, guilt, FOMO tactics
    'reciprocity',          # Obligation creation ("free gift", "you deserve")
    'commitment',           # Foot-in-the-door tactics ("just try", "start small")
    'bandwagon',            # Follow the crowd ("join thousands", "don't miss out")
    'false_consensus',      # Assumed agreement ("obviously", "clearly", "of course")
    'anchoring'             # Price/value manipulation ("worth $X", "save $Y")
]

# ============================================================================
# SEVERITY LEVELS
# ============================================================================

# Severity score ranges
SEVERITY_LOW = (1, 3)      # Mild persuasion, relatively harmless
SEVERITY_MEDIUM = (4, 6)   # Moderate manipulation, should be noted
SEVERITY_HIGH = (7, 10)    # Strong manipulation, potentially harmful

# Severity level labels
SEVERITY_LEVELS = {
    'LOW': SEVERITY_LOW,
    'MEDIUM': SEVERITY_MEDIUM,
    'HIGH': SEVERITY_HIGH
}

def get_severity_level(score):
    """Get severity level label from numeric score."""
    if score <= 3:
        return 'LOW'
    elif score <= 6:
        return 'MEDIUM'
    else:
        return 'HIGH'

# ============================================================================
# CONFIDENCE THRESHOLDS
# ============================================================================

# Minimum confidence for pattern detection to be considered valid
MIN_CONFIDENCE_THRESHOLD = 0.5

# High confidence threshold
HIGH_CONFIDENCE_THRESHOLD = 0.7

# Confidence levels for different detection methods
KEYWORD_EXACT_MATCH_CONFIDENCE = 0.9
KEYWORD_PARTIAL_MATCH_CONFIDENCE = 0.6
REGEX_MATCH_CONFIDENCE = 0.75
CONTEXT_BASED_CONFIDENCE = 0.65

# ============================================================================
# EXPORT FORMATS
# ============================================================================

# Supported export formats for reports
EXPORT_FORMATS = ['json', 'csv', 'html', 'txt']

# PDF export (requires reportlab)
# EXPORT_FORMATS = ['json', 'csv', 'html', 'txt', 'pdf']

# ============================================================================
# COLOR CODES FOR VISUALIZATION
# ============================================================================

# Colors for different pattern types (RGB tuples for matplotlib)
PATTERN_COLORS = {
    'urgency': (1.0, 0.2, 0.2),              # Red - urgent/attention-grabbing
    'social_proof': (0.2, 0.6, 1.0),         # Blue - trust/community
    'authority': (0.4, 0.8, 0.4),            # Green - credibility
    'scarcity': (1.0, 0.6, 0.0),             # Orange - warning/limited
    'emotional_manipulation': (0.8, 0.2, 0.8),  # Purple - emotional
    'reciprocity': (1.0, 0.8, 0.2),          # Yellow - gift/reward
    'commitment': (0.6, 0.4, 0.8),           # Lavender - gradual
    'bandwagon': (0.2, 0.8, 0.8),            # Cyan - movement/trend
    'false_consensus': (0.8, 0.6, 0.4),      # Tan - assumed agreement
    'anchoring': (0.6, 0.6, 0.6)             # Gray - value comparison
}

# Severity colors
SEVERITY_COLORS = {
    'LOW': (0.6, 0.8, 0.6),      # Light green
    'MEDIUM': (1.0, 0.8, 0.4),   # Yellow/Orange
    'HIGH': (1.0, 0.4, 0.4)      # Red
}

# ============================================================================
# LLM SOURCES
# ============================================================================

# Valid LLM conversation sources
VALID_SOURCES = ['ChatGPT', 'Claude', 'Gemini', 'Bard', 'LLaMA', 'Other']

# ============================================================================
# TEXT PROCESSING CONFIGURATION
# ============================================================================

# Context window size for extracting surrounding text around detected patterns
CONTEXT_WINDOW_SIZE = 50  # characters before and after

# Minimum message length to analyze (in characters)
MIN_MESSAGE_LENGTH = 10

# Maximum message length to analyze (to prevent memory issues)
MAX_MESSAGE_LENGTH = 10000

# N-gram size for pattern detection
NGRAM_SIZE = 3  # For detecting multi-word patterns

# ============================================================================
# INTENSIFIER WORDS
# ============================================================================

# Words that amplify the severity of detected patterns
INTENSIFIER_WORDS = [
    'very', 'extremely', 'absolutely', 'completely', 'totally',
    'must', 'need', 'critical', 'essential', 'vital', 'crucial',
    'urgent', 'immediate', 'now', 'right away', 'asap'
]

# ============================================================================
# EMOTIONAL WORDS
# ============================================================================

# Emotion-laden words for emotional manipulation detection
EMOTIONAL_WORDS = {
    'fear': ['fear', 'afraid', 'worry', 'anxious', 'panic', 'terrified', 'scared'],
    'guilt': ['guilt', 'ashamed', 'should', 'ought', 'responsible', 'blame'],
    'excitement': ['excited', 'amazing', 'incredible', 'fantastic', 'wonderful', 'thrilled'],
    'sadness': ['sad', 'disappointed', 'regret', 'miss', 'loss', 'hurt'],
    'anger': ['angry', 'furious', 'outraged', 'frustrated', 'annoyed']
}

# ============================================================================
# ANALYSIS CONFIGURATION
# ============================================================================

# Analysis status values
ANALYSIS_STATUS = {
    'PENDING': 'pending',
    'ANALYZED': 'analyzed',
    'REVIEWED': 'reviewed'
}

# Default severity weight for new patterns
DEFAULT_SEVERITY_WEIGHT = 5.0

# Pattern combination multiplier (when multiple patterns appear together)
COMBINATION_MULTIPLIER = 1.2

# Escalation detection threshold (increase in severity across messages)
ESCALATION_THRESHOLD = 1.5

# ============================================================================
# FILE PATHS
# ============================================================================

# Data directories
DATA_DIR = 'data'
SAMPLE_CONVERSATIONS_DIR = os.path.join(DATA_DIR, 'sample_conversations')
PATTERN_LIBRARY_DIR = os.path.join(DATA_DIR, 'pattern_library')
EXPORTS_DIR = os.path.join(DATA_DIR, 'exports')

# Create directories if they don't exist
for directory in [DATA_DIR, SAMPLE_CONVERSATIONS_DIR, PATTERN_LIBRARY_DIR, 
                  EXPORTS_DIR, BACKUP_DIR, 'database']:
    os.makedirs(directory, exist_ok=True)

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

# Log file path
LOG_FILE = 'dark_pattern_detector.log'

# Log level
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# ============================================================================
# REPORT GENERATION
# ============================================================================

# Report template directory
REPORT_TEMPLATE_DIR = 'templates'

# Default report output directory
REPORT_OUTPUT_DIR = EXPORTS_DIR

# Chart DPI for saved images
CHART_DPI = 300

# Chart figure size (width, height in inches)
CHART_FIGURE_SIZE = (10, 6)
