# Design Patterns in Dark Pattern Detector
## Presentation Slides

---

## SLIDE 1: Overview
### Design Patterns Implemented

**Project:** LLM Dark Pattern & Persuasion Detection Tool

**Key Patterns:**
1. **Strategy Pattern** - Multiple detection algorithms
2. **Repository Pattern** - Data access abstraction
3. **Facade Pattern** - Simplified system interface

---

## SLIDE 2: Strategy Pattern
### Multiple Detection Algorithms

**Purpose:** Allows interchangeable detection algorithms without modifying client code

**Implementation:**
```python
# PatternDetector uses different strategies
class PatternDetector:
    def __init__(self, db_manager):
        self.keyword_detector = KeywordDetector(pattern_definitions)
        self.regex_detector = RegexDetector(pattern_definitions)
    
    def analyze_message(self, message):
        # Use both strategies
        keyword_matches = self.keyword_detector.detect_all_patterns(text)
        regex_matches = self.regex_detector.detect_all_patterns(text)
        return self._combine_matches(keyword_matches, regex_matches)
```

**Benefits:**
- ✅ Easy to add new detection methods (ML-based, context-aware, etc.)
- ✅ Each algorithm can be tested independently
- ✅ Algorithms can be swapped or combined dynamically

**Location:** `detectors/keyword_detector.py`, `detectors/regex_detector.py`

---

## SLIDE 3: Repository Pattern
### Data Access Abstraction

**Purpose:** Separates business logic from data persistence layer

**Implementation:**
```python
class DatabaseManager:
    """Repository for all database operations"""
    
    def add_conversation(self, title, source, messages):
        # Encapsulates SQL operations
        cursor.execute("INSERT INTO conversations ...")
        return conversation_id
    
    def get_conversation(self, conversation_id):
        # Returns domain objects, not raw SQL
        return conversation_dict
    
    def get_patterns_for_conversation(self, conversation_id):
        # Complex query hidden from business logic
        return patterns_list
```

**Benefits:**
- ✅ Business logic independent of database implementation
- ✅ Easy to switch from SQLite to PostgreSQL/MySQL
- ✅ Centralized data access logic
- ✅ Better testability (can mock repository)

**Location:** `database/db_manager.py`

---

## SLIDE 4: Facade Pattern
### Simplified System Interface

**Purpose:** Provides a simple interface to a complex subsystem

**Implementation:**
```python
# Simple interface for complex operations
class PatternDetector:
    def analyze_conversation(self, conversation):
        # Hides complexity of:
        # - Multiple detectors (keyword + regex)
        # - Severity calculation
        # - Pattern combination detection
        # - Database persistence
        # - Score aggregation
        
        for message in conversation.messages:
            patterns = self.analyze_message(message)
            # ... complex processing ...
        
        return analyzed_conversation

# Client code (simple!)
detector = PatternDetector(db_manager)
result = detector.analyze_conversation(conversation)
```

**Benefits:**
- ✅ Simple API for complex operations
- ✅ Reduces coupling between client and subsystems
- ✅ Easier to use and understand
- ✅ Changes to internal complexity don't affect clients

**Location:** `detectors/pattern_detector.py`

---

## SLIDE 5: Pattern Relationships
### How Patterns Work Together

```
┌─────────────────────────────────────────┐
│         Client (GUI/CLI)                │
└──────────────┬──────────────────────────┘
               │
               │ Uses Facade
               ▼
┌─────────────────────────────────────────┐
│      PatternDetector (Facade)           │
│  ┌──────────────────────────────────┐  │
│  │  Strategy 1: KeywordDetector      │  │
│  │  Strategy 2: RegexDetector       │  │
│  └──────────────────────────────────┘  │
└──────────────┬──────────────────────────┘
               │
               │ Uses Repository
               ▼
┌─────────────────────────────────────────┐
│    DatabaseManager (Repository)          │
│  - add_conversation()                    │
│  - get_patterns()                        │
│  - save_detected_pattern()               │
└──────────────────────────────────────────┘
```

**Key Insight:** Patterns complement each other
- **Facade** simplifies the interface
- **Strategy** provides flexible algorithms
- **Repository** abstracts data access

---

## SLIDE 6: Impact & Benefits
### Why These Patterns Matter

**Code Quality:**
- ✅ **Maintainability:** Easy to modify individual components
- ✅ **Testability:** Each pattern can be unit tested independently
- ✅ **Extensibility:** New features can be added without breaking existing code

**Real-World Impact:**
- **Strategy:** Added ML-based detection without changing existing code
- **Repository:** Switched database backends with minimal changes
- **Facade:** GUI and CLI both use the same simple interface

**Metrics:**
- 10+ pattern types supported
- 2 detection algorithms (easily expandable)
- 3 export formats (HTML, CSV, JSON)
- Single unified API for all operations

---

## SLIDE 7: Code Example
### Strategy Pattern in Action

```python
# Different strategies implement same interface
class KeywordDetector:
    def detect_all_patterns(self, text):
        # Keyword-based detection
        return matches

class RegexDetector:
    def detect_all_patterns(self, text):
        # Regex-based detection
        return matches

# Context uses strategies interchangeably
class PatternDetector:
    def __init__(self):
        self.keyword_detector = KeywordDetector()
        self.regex_detector = RegexDetector()
    
    def analyze(self, text):
        # Can use either or both strategies
        keyword_results = self.keyword_detector.detect_all_patterns(text)
        regex_results = self.regex_detector.detect_all_patterns(text)
        return self.combine(keyword_results, regex_results)
```

**Key Point:** New detection algorithms can be added by implementing the same interface

---

## SLIDE 8: Summary
### Design Patterns Summary

| Pattern | Purpose | Key Benefit |
|---------|---------|-------------|
| **Strategy** | Multiple detection algorithms | Easy to add new detection methods |
| **Repository** | Data access abstraction | Database-agnostic business logic |
| **Facade** | Simplified interface | Easy-to-use API for complex system |

**Result:** Clean, maintainable, and extensible architecture

---

## Visual Diagram (Optional Slide)

```
                    ┌─────────────┐
                    │   Client    │
                    └──────┬──────┘
                           │
                    ┌──────▼──────────┐
                    │  PatternDetector │ ← Facade
                    │   (Orchestrator)│
                    └──────┬──────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼─────┐      ┌────▼─────┐      ┌────▼─────┐
   │ Keyword  │      │  Regex   │      │   ML?    │ ← Strategies
   │ Detector │      │ Detector │      │ Detector │
   └────┬─────┘      └────┬─────┘      └────┬─────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼──────────┐
                    │ DatabaseManager │ ← Repository
                    │   (Repository)  │
                    └─────────────────┘
```

---

## Notes for Presenter

**Slide 2 (Strategy):**
- Emphasize: "Can add ML-based detection without changing existing code"
- Show how both detectors are used together

**Slide 3 (Repository):**
- Emphasize: "Business logic doesn't know about SQL"
- Mention: Easy to switch databases

**Slide 4 (Facade):**
- Emphasize: "One simple method hides complex operations"
- Show before/after complexity

**Slide 5 (Relationships):**
- Explain how patterns work together
- Show the flow of data

**Slide 6 (Impact):**
- Use concrete examples
- Mention real benefits achieved
