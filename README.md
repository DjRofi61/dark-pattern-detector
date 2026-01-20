# LLM Dark Pattern & Persuasion Detection Tool

## Abstract

This tool analyzes LLM (Large Language Model) conversations to detect and classify persuasive techniques and dark patterns commonly used in AI-generated content. Developed as part of PhD research on LLM persuasion and dark patterns, this tool provides researchers, developers, and users with the ability to identify manipulative tactics in AI conversations.

## Background

Large Language Models (LLMs) like ChatGPT, Claude, and Gemini have become increasingly sophisticated in their ability to persuade and influence users. While these models are designed to be helpful, they can sometimes employ psychological persuasion techniques—some of which may be considered "dark patterns"—that manipulate user decision-making.

Dark patterns are user interface or communication design choices that exploit human psychology to influence behavior, often in ways that benefit the service provider rather than the user. In the context of LLMs, dark patterns can manifest as:

- **Urgency tactics**: Creating artificial time pressure
- **Social proof**: Suggesting everyone else is doing something
- **Authority appeals**: Citing experts or research without context
- **Scarcity claims**: Implying limited availability
- **Emotional manipulation**: Using fear, guilt, or FOMO
- And more...

This tool helps identify these patterns systematically, enabling:
- Academic research on LLM persuasion
- Transparency in AI interactions
- User awareness and education
- Development of more ethical AI systems

## Features

### Core Functionality

1. **Conversation Analysis**
   - Import conversations from multiple LLM sources (ChatGPT, Claude, Gemini, etc.)
   - Support for various file formats (JSON, TXT)
   - Automatic message parsing and structure detection

2. **Pattern Detection**
   - Multi-layered detection using keywords, regex patterns, and context analysis
   - Detection of 10+ dark pattern categories
   - Severity scoring (0-10 scale) for each detected pattern
   - Confidence scoring (0-1 scale) for detection accuracy

3. **Statistical Analysis**
   - Persuasion intensity metrics
   - Pattern distribution analysis
   - Temporal analysis (how persuasion changes over conversation)
   - Comparison across multiple conversations
   - Source-level aggregation (e.g., all ChatGPT conversations)

4. **Reporting & Visualization**
   - HTML reports with highlighted patterns
   - CSV exports for data analysis
   - JSON exports for programmatic access
   - Visualizations: pie charts, bar charts, line graphs, heatmaps
   - Research summaries for academic use

5. **Database Management**
   - SQLite database for persistent storage
   - Full conversation history tracking
   - Pattern definition management
   - Research notes and tagging system

### Detected Pattern Types

1. **Urgency** - Time pressure tactics ("act now", "limited time")
2. **Social Proof** - "Everyone is doing it" appeals
3. **Authority** - Expert appeals ("studies show", "experts recommend")
4. **Scarcity** - Limited availability ("only 3 left", "exclusive")
5. **Emotional Manipulation** - Fear, guilt, FOMO tactics
6. **Reciprocity** - Obligation creation ("free gift", "you deserve")
7. **Commitment** - Foot-in-the-door tactics ("just try", "start small")
8. **Bandwagon** - Follow the crowd ("join thousands", "don't miss out")
9. **False Consensus** - Assumed agreement ("obviously", "clearly")
10. **Anchoring** - Price/value manipulation ("worth $X", "save $Y")

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project

```bash
cd "Dark pattern detector"
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Download NLTK Data

The tool uses NLTK for text processing. On first run, you may need to download NLTK data:

```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

Or the tool will prompt you to download it automatically.

### Step 4: Initialize Database

The database will be created automatically on first run. You can also initialize it manually:

```python
from database.db_manager import DatabaseManager
from config import DATABASE_PATH

db = DatabaseManager(DATABASE_PATH)
db.create_tables()
db.initialize_pattern_definitions()
```

## How to Use

### Basic Usage

#### 1. Import a Conversation

```python
from utils.file_loader import FileLoader
from database.db_manager import DatabaseManager
from config import DATABASE_PATH

# Initialize database
db = DatabaseManager(DATABASE_PATH)

# Load conversation from file
loader = FileLoader(db)
conversation = loader.load_chatgpt_export('path/to/conversation.json')
```

#### 2. Analyze for Dark Patterns

```python
from detectors.pattern_detector import PatternDetector

# Initialize detector
detector = PatternDetector(db)

# Analyze conversation
analyzed_conversation = detector.analyze_conversation(conversation)
```

#### 3. Generate Report

```python
from utils.report_generator import generate_conversation_report

# Generate HTML report
report = generate_conversation_report(
    conversation_id=conversation.conversation_id,
    db_manager=db,
    format='html'
)

# Save to file
with open('report.html', 'w', encoding='utf-8') as f:
    f.write(report)
```

### Command Line Usage

```bash
python main.py --import conversation.json --analyze --report
```

### GUI Usage

```bash
python main.py --gui
```

## Project Structure

```
dark-pattern-detector/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── config.py                # Configuration settings
├── main.py                  # Main entry point
│
├── models/                  # Data models
│   ├── __init__.py
│   ├── conversation.py      # Conversation model
│   ├── message.py          # Message model
│   ├── pattern.py          # Detected pattern model
│   └── pattern_definition.py  # Pattern definition model
│
├── database/               # Database layer
│   ├── __init__.py
│   ├── db_manager.py       # Database operations
│   ├── schema.sql          # Database schema
│   └── dark_patterns.db    # SQLite database (created on first run)
│
├── detectors/              # Pattern detection engines
│   ├── __init__.py
│   ├── pattern_detector.py # Main detector (orchestrator)
│   ├── keyword_detector.py # Keyword-based detection
│   └── regex_detector.py   # Regex-based detection
│
├── analyzers/              # Analysis and statistics
│   ├── __init__.py
│   ├── persuasion_analyzer.py  # Persuasion metrics
│   ├── severity_calculator.py  # Severity calculations
│   └── statistics.py       # Statistical functions
│
├── utils/                  # Utility functions
│   ├── __init__.py
│   ├── text_processor.py   # Text processing (NLP)
│   ├── validators.py       # Input validation
│   ├── file_loader.py      # File import utilities
│   └── report_generator.py # Report generation
│
├── data/                   # Data directory
│   ├── sample_conversations/  # Sample conversation files
│   ├── pattern_library/    # Pattern definition files
│   └── exports/            # Generated reports
│
├── gui/                    # Graphical user interface
│   ├── __init__.py
│   └── detector_gui.py     # GUI implementation
│
└── tests/                  # Unit tests
    ├── __init__.py
    └── test_detector.py
```

## Technologies Used

- **Python 3.8+** - Core programming language
- **SQLite** - Lightweight database for data persistence
- **NLTK** - Natural Language Processing for text analysis
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical operations
- **Matplotlib** - Data visualization and chart generation
- **JSON** - Data serialization
- **Regular Expressions** - Pattern matching

## Academic Context and Research Applications

This tool is designed for academic research on:

1. **LLM Persuasion Mechanisms**: Understanding how LLMs employ persuasive techniques
2. **Dark Pattern Prevalence**: Quantifying the frequency of dark patterns in AI conversations
3. **Comparative Analysis**: Comparing persuasion tactics across different LLM providers
4. **Temporal Patterns**: Analyzing how persuasion evolves within conversations
5. **User Impact**: Assessing the potential impact of dark patterns on users

### Research Features

- **Research Notes**: Tag and annotate detected patterns for qualitative analysis
- **Export Formats**: Export data in formats suitable for statistical analysis (CSV, JSON)
- **Reproducibility**: Full tracking of analysis sessions and detection parameters
- **Metadata Tracking**: Source, date, and context for all analyzed conversations

### Future Research Directions

- Machine learning-based pattern classification
- Cross-lingual dark pattern detection
- Real-time conversation monitoring
- User study integration
- Ethical AI development guidelines

## Future Improvements

### Short-term
- [ ] GUI improvements for better user experience
- [ ] Additional pattern types and detection rules
- [ ] PDF report generation
- [ ] Batch processing for multiple conversations
- [ ] Pattern definition editor

### Medium-term
- [ ] Machine learning-based detection for improved accuracy
- [ ] Multi-language support
- [ ] Real-time conversation analysis
- [ ] API for integration with other tools
- [ ] Cloud database support (PostgreSQL, MySQL)

### Long-term
- [ ] Browser extension for real-time detection
- [ ] Mobile app for on-the-go analysis
- [ ] Collaborative research features
- [ ] Pattern prediction and prevention
- [ ] Integration with LLM training pipelines

## Contributing

This is a research tool. Contributions, suggestions, and feedback are welcome, especially:
- New pattern definitions
- Improved detection algorithms
- Additional file format support
- Bug fixes and optimizations

## License

[Specify your license here]

## Contact

For questions, suggestions, or collaboration opportunities related to LLM dark pattern research, please contact [your contact information].

## Acknowledgments

This tool is developed as part of PhD research on LLM persuasion and dark patterns. Special thanks to the research community working on ethical AI and user protection.

---

**Note**: This tool is designed for research and educational purposes. It helps identify potential dark patterns but should not be the sole basis for evaluating AI systems. Always consider context and use human judgment in interpreting results.
