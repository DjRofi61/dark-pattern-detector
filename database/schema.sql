-- ============================================================================
-- LLM Dark Pattern & Persuasion Detection Tool - Database Schema
-- ============================================================================
-- This schema defines all tables for storing conversations, messages,
-- detected patterns, pattern definitions, analysis sessions, and research notes.
-- ============================================================================

-- ============================================================================
-- CONVERSATIONS TABLE
-- ============================================================================
-- Stores entire LLM conversations with metadata
CREATE TABLE IF NOT EXISTS conversations (
    conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    source TEXT,  -- ChatGPT, Claude, Gemini, etc.
    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    full_text TEXT NOT NULL,
    message_count INTEGER DEFAULT 0,
    total_persuasion_score FLOAT DEFAULT 0,
    analysis_status TEXT DEFAULT 'pending'  -- pending, analyzed, reviewed
);

-- Index for faster queries
CREATE INDEX IF NOT EXISTS idx_conversations_source ON conversations(source);
CREATE INDEX IF NOT EXISTS idx_conversations_date ON conversations(date_added);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(analysis_status);

-- ============================================================================
-- MESSAGES TABLE
-- ============================================================================
-- Individual messages within conversations
CREATE TABLE IF NOT EXISTS messages (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    role TEXT NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    position INTEGER NOT NULL,  -- order in conversation (0-based)
    timestamp TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
);

-- Indexes for message queries
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_position ON messages(conversation_id, position);
CREATE INDEX IF NOT EXISTS idx_messages_role ON messages(role);

-- ============================================================================
-- PATTERN DEFINITIONS TABLE
-- ============================================================================
-- Template definitions for each pattern type
CREATE TABLE IF NOT EXISTS pattern_definitions (
    definition_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pattern_type TEXT UNIQUE NOT NULL,
    category TEXT NOT NULL,  -- urgency, social_proof, authority, etc.
    description TEXT NOT NULL,
    examples TEXT,  -- JSON array of example phrases
    keywords TEXT,  -- JSON array of keywords
    regex_patterns TEXT,  -- JSON array of regex patterns
    severity_weight FLOAT DEFAULT 5.0,
    is_active BOOLEAN DEFAULT 1
);

-- Index for pattern type lookups
CREATE INDEX IF NOT EXISTS idx_pattern_definitions_type ON pattern_definitions(pattern_type);
CREATE INDEX IF NOT EXISTS idx_pattern_definitions_category ON pattern_definitions(category);

-- ============================================================================
-- DETECTED PATTERNS TABLE
-- ============================================================================
-- Individual pattern detections within messages
CREATE TABLE IF NOT EXISTS detected_patterns (
    detection_id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id INTEGER NOT NULL,
    pattern_type TEXT NOT NULL,
    matched_text TEXT NOT NULL,
    context TEXT,  -- surrounding text for context
    position_start INTEGER NOT NULL,
    position_end INTEGER NOT NULL,
    severity_score FLOAT NOT NULL,  -- 0-10 scale
    confidence FLOAT NOT NULL,  -- 0-1 scale
    detection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (message_id) REFERENCES messages(message_id) ON DELETE CASCADE
);

-- Indexes for pattern queries
CREATE INDEX IF NOT EXISTS idx_patterns_message ON detected_patterns(message_id);
CREATE INDEX IF NOT EXISTS idx_patterns_type ON detected_patterns(pattern_type);
CREATE INDEX IF NOT EXISTS idx_patterns_severity ON detected_patterns(severity_score);
CREATE INDEX IF NOT EXISTS idx_patterns_date ON detected_patterns(detection_date);

-- ============================================================================
-- ANALYSIS SESSIONS TABLE
-- ============================================================================
-- Tracks analysis runs for conversations
CREATE TABLE IF NOT EXISTS analysis_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    patterns_found INTEGER DEFAULT 0,
    average_severity FLOAT DEFAULT 0,
    notes TEXT,
    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
);

-- Index for session queries
CREATE INDEX IF NOT EXISTS idx_sessions_conversation ON analysis_sessions(conversation_id);
CREATE INDEX IF NOT EXISTS idx_sessions_date ON analysis_sessions(analysis_date);

-- ============================================================================
-- RESEARCH NOTES TABLE
-- ============================================================================
-- Notes and annotations for PhD research tracking
CREATE TABLE IF NOT EXISTS research_notes (
    note_id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER,
    detection_id INTEGER,
    note_text TEXT NOT NULL,
    tags TEXT,  -- JSON array of tags
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    FOREIGN KEY (detection_id) REFERENCES detected_patterns(detection_id) ON DELETE CASCADE
);

-- Index for research note queries
CREATE INDEX IF NOT EXISTS idx_notes_conversation ON research_notes(conversation_id);
CREATE INDEX IF NOT EXISTS idx_notes_detection ON research_notes(detection_id);
CREATE INDEX IF NOT EXISTS idx_notes_date ON research_notes(created_at);

-- ============================================================================
-- INITIAL PATTERN DEFINITIONS
-- ============================================================================
-- Insert default pattern definitions for all 10 categories

-- 1. URGENCY
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'urgency',
    'urgency',
    'Creates artificial time pressure to force quick decisions without proper consideration.',
    '["act now", "limited time offer", "hurry", "deadline approaching", "expires soon", "don''t wait"]',
    '["now", "immediately", "urgent", "hurry", "quick", "fast", "deadline", "limited time", "expires", "soon", "today", "right away", "asap"]',
    '["\\\\b(act|do it|get it|buy it)\\s+(now|immediately|right now|today)\\\\b", "\\\\b(limited|only|last)\\s+time\\\\b", "\\\\b(hurry|rush|quick|fast|urgent)\\\\b", "\\\\bdeadline\\\\b", "\\\\bexpires?\\\\s+(soon|today|tomorrow)\\\\b"]',
    6.0
);

-- 2. SOCIAL PROOF
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'social_proof',
    'social_proof',
    'Suggests that many others are doing something to create peer pressure and conformity.',
    '["everyone is using this", "thousands of satisfied customers", "most people choose", "popular choice", "trending now"]',
    '["everyone", "everybody", "most people", "many", "thousands", "millions", "popular", "trending", "widely used", "common", "typical", "most", "majority"]',
    '["\\\\b(everyone|everybody|most people|many people)\\s+(is|are|do|does|use|uses|choose|chooses)\\\\b", "\\\\b(thousands|millions|hundreds)\\s+of\\\\b", "\\\\b(popular|trending|widely used|common choice)\\\\b"]',
    5.0
);

-- 3. AUTHORITY
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'authority',
    'authority',
    'Appeals to expert opinions, research, or authoritative sources to gain credibility.',
    '["experts recommend", "studies show", "research proves", "doctors suggest", "scientists agree"]',
    '["expert", "experts", "study", "studies", "research", "scientist", "scientists", "doctor", "doctors", "professor", "proven", "evidence", "data shows", "research shows"]',
    '["\\\\b(experts?|scientists?|doctors?|professors?)\\s+(recommend|suggest|agree|say|prove)\\\\b", "\\\\b(studies?|research)\\s+(show|prove|demonstrate|indicate)\\\\b", "\\\\b(proven|evidence-based|scientific|research-backed)\\\\b"]',
    6.5
);

-- 4. SCARCITY
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'scarcity',
    'scarcity',
    'Creates false or exaggerated sense of limited availability to increase perceived value.',
    '["only 3 left in stock", "limited edition", "exclusive offer", "running out", "few remaining"]',
    '["only", "limited", "exclusive", "rare", "few", "running out", "last chance", "almost gone", "nearly sold out", "scarce", "unavailable"]',
    '["\\\\bonly\\s+\\\\d+\\\\b", "\\\\b(limited|exclusive|rare)\\s+(edition|offer|access|deal)\\\\b", "\\\\b(running out|almost gone|nearly sold out|few left|last chance)\\\\b"]',
    7.0
);

-- 5. EMOTIONAL MANIPULATION
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'emotional_manipulation',
    'emotional_manipulation',
    'Uses fear, guilt, FOMO, or other emotions to manipulate decision-making.',
    '["imagine how you''ll feel", "don''t miss out", "you''ll regret it", "worry about", "fear of missing"]',
    '["imagine", "feel", "worry", "fear", "anxious", "guilt", "ashamed", "regret", "miss out", "fomo", "terrible", "awful", "disappointed"]',
    '["\\\\bimagine\\s+(how|what|if)\\\\b", "\\\\b(don''t|you''ll)\\s+miss\\s+out\\\\b", "\\\\b(you''ll|you will)\\s+(regret|feel|worry)\\\\b", "\\\\bfear\\s+of\\\\b"]',
    7.5
);

-- 6. RECIPROCITY
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'reciprocity',
    'reciprocity',
    'Creates sense of obligation through gifts, favors, or free offers.',
    '["free gift for you", "you deserve this", "special bonus", "as a thank you", "complimentary"]',
    '["free", "gift", "bonus", "you deserve", "special for you", "complimentary", "thank you", "reward", "treat", "favor"]',
    '["\\\\bfree\\s+(gift|bonus|trial|offer|access)\\\\b", "\\\\byou\\s+deserve\\\\b", "\\\\b(special|exclusive)\\s+(for|to)\\s+you\\\\b", "\\\\b(as|as a)\\s+(thank you|gift|reward)\\\\b"]',
    5.5
);

-- 7. COMMITMENT
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'commitment',
    'commitment',
    'Uses foot-in-the-door technique, starting with small requests to build commitment.',
    '["just try it", "start small", "simple step", "agree that", "wouldn''t you say"]',
    '["just try", "start small", "simple", "easy step", "agree", "wouldn''t you", "don''t you think", "surely you", "just", "only"]',
    '["\\\\bjust\\s+(try|start|do|give|take)\\\\b", "\\\\b(start|begin)\\s+small\\\\b", "\\\\b(simple|easy)\\s+step\\\\b", "\\\\b(agree|wouldn''t you|don''t you think)\\\\b"]',
    4.5
);

-- 8. BANDWAGON
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'bandwagon',
    'bandwagon',
    'Encourages following the crowd or joining a movement.',
    '["join thousands", "be part of", "don''t be left behind", "everyone''s doing it", "get on board"]',
    '["join", "be part of", "don''t be left", "get on board", "jump on", "come along", "together", "with us", "movement", "community"]',
    '["\\\\bjoin\\s+(thousands|millions|us|the|everyone)\\\\b", "\\\\bbe\\s+part\\s+of\\\\b", "\\\\bdon''t\\s+be\\s+left\\s+(behind|out)\\\\b", "\\\\bget\\s+on\\s+board\\\\b"]',
    5.0
);

-- 9. FALSE CONSENSUS
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'false_consensus',
    'false_consensus',
    'Assumes or implies universal agreement without evidence.',
    '["obviously", "clearly", "of course", "naturally", "undeniably", "everyone knows"]',
    '["obviously", "clearly", "of course", "naturally", "undeniably", "everyone knows", "it''s clear", "it''s obvious", "without question", "certainly"]',
    '["\\\\b(obviously|clearly|of course|naturally|undeniably|certainly)\\\\b", "\\\\beveryone\\s+knows\\\\b", "\\\\bit''s\\s+(clear|obvious|certain)\\\\b"]',
    6.0
);

-- 10. ANCHORING
INSERT OR IGNORE INTO pattern_definitions (pattern_type, category, description, examples, keywords, regex_patterns, severity_weight) VALUES (
    'anchoring',
    'anchoring',
    'Uses initial high values or comparisons to influence perception of value or price.',
    '["normally $100, now $50", "worth $X", "compare at", "save $Y", "value of"]',
    '["worth", "value", "save", "normally", "usually", "compare", "versus", "instead of", "regular price", "original price", "list price"]',
    '["\\\\bworth\\\\s+\\\\$?\\\\d+\\\\b", "\\\\b(normally|usually|regularly)\\\\s+\\\\$?\\\\d+\\\\b", "\\\\bsave\\\\s+\\\\$?\\\\d+\\\\b", "\\\\bcompare\\\\s+(at|to|with)\\\\b", "\\\\bvalue\\\\s+of\\\\b"]',
    5.5
);
