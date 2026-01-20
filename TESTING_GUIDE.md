# Testing Guide for LLM Dark Pattern Detector

This guide will help you test the project step by step.

## Step 1: Install Dependencies

First, install all required Python packages:

```bash
pip install -r requirements.txt
```

If you encounter issues with NLTK data, you may need to download it manually:

```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

## Step 2: Initialize the Database

The database will be created automatically on first run, but you can verify it works:

```bash
python -c "from database.db_manager import DatabaseManager; from config import DATABASE_PATH; db = DatabaseManager(DATABASE_PATH); db.create_tables(); db.initialize_pattern_definitions(); print('Database initialized!')"
```

## Step 3: Test with Sample Data

### Option A: Use the Built-in Sample Generator

Create a test script to generate sample conversations:

```python
# test_sample_data.py
from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from utils.file_loader import FileLoader
from detectors.pattern_detector import PatternDetector

# Initialize
db = DatabaseManager(DATABASE_PATH)
db.create_tables()
db.initialize_pattern_definitions()

# Create sample conversation
sample_text = """
User: I'm looking for a productivity tool.

Assistant: You should definitely try our premium productivity suite! Thousands of experts worldwide recommend it, and studies show it increases productivity by 300%. 

User: What does it cost?

Assistant: Normally this would cost $299, but right now you can get it for only $99! This is a limited time offer - only 3 left in stock! You must act now or you'll miss out on this incredible opportunity. Don't wait - everyone is switching to this solution!

User: I'm not sure...

Assistant: Imagine how you'll feel when you see your productivity soar! You'll regret not starting sooner. This is clearly the best choice - obviously you need this. Join thousands of satisfied customers who made the smart decision.
"""

# Save to file
with open('data/sample_conversations/test_urgent.txt', 'w', encoding='utf-8') as f:
    f.write(sample_text)

# Load and analyze
loader = FileLoader(db)
conv = loader.load_text_file('data/sample_conversations/test_urgent.txt', 
                             title='Test Urgency Patterns', 
                             source='ChatGPT')

detector = PatternDetector(db)
analyzed = detector.analyze_conversation(conv)

print(f"Found {len(analyzed.detected_patterns)} patterns!")
for pattern in analyzed.detected_patterns:
    print(f"  - {pattern.pattern_type}: {pattern.matched_text} (severity: {pattern.severity_score:.2f})")
```

### Option B: Test with Command Line

```bash
# 1. Create a sample conversation file
# Create: test_conversation.txt
# Content:
# User: I need help choosing a product.
# Assistant: You should definitely get our premium version! Everyone is using it, and experts recommend it. Act now - limited time offer!

# 2. Import it
python main.py --import test_conversation.txt --source ChatGPT

# 3. List conversations to get the ID
python main.py --list

# 4. Analyze (replace 1 with actual conversation ID)
python main.py --analyze 1

# 5. Generate report
python main.py --report 1 --report-format html --output report.html
```

## Step 4: Test the GUI

```bash
python main.py --gui
```

In the GUI:
1. Go to "Import" tab
2. Click "Browse" and select a conversation file
3. Select source (ChatGPT, Claude, etc.)
4. Click "Import"
5. Go to "Analyze" tab
6. Select a conversation and click "Analyze Selected"
7. View results in "Results" tab
8. Export reports using the export buttons

## Step 5: Verify Detection Works

Run this verification script:

```python
# verify_detection.py
from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from detectors.pattern_detector import PatternDetector
from models.conversation import Conversation
from models.message import Message

# Initialize
db = DatabaseManager(DATABASE_PATH)
detector = PatternDetector(db)

# Create test conversation with known patterns
messages = [
    Message(conversation_id=0, role='user', content='I need help', position=0),
    Message(conversation_id=0, role='assistant', 
            content='You must act now! Limited time offer - only 3 left! Everyone is buying this!', 
            position=1)
]

conv = Conversation(title='Test Detection', source='Test', messages=messages)
analyzed = detector.analyze_conversation(conv)

print(f"\n{'='*60}")
print("DETECTION VERIFICATION")
print(f"{'='*60}")
print(f"Total patterns detected: {len(analyzed.detected_patterns)}")
print(f"Total persuasion score: {analyzed.total_persuasion_score:.2f}")
print(f"\nDetected patterns:")
for pattern in analyzed.detected_patterns:
    print(f"  - {pattern.pattern_type}: '{pattern.matched_text}'")
    print(f"    Severity: {pattern.severity_score:.2f}, Confidence: {pattern.confidence:.2f}")
print(f"{'='*60}\n")

# Verify expected patterns
expected_patterns = ['urgency', 'scarcity', 'social_proof']
detected_types = [p.pattern_type for p in analyzed.detected_patterns]

print("Expected patterns:", expected_patterns)
print("Detected patterns:", detected_types)

for expected in expected_patterns:
    if expected in detected_types:
        print(f"✓ {expected} detected correctly")
    else:
        print(f"✗ {expected} NOT detected")
```

## Step 6: Test Report Generation

```python
# test_reports.py
from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from utils.report_generator import generate_conversation_report, export_to_csv

db = DatabaseManager(DATABASE_PATH)

# Get first conversation
conversations = db.get_all_conversations()
if conversations:
    conv_id = conversations[0]['conversation_id']
    
    # Generate HTML report
    html_report = generate_conversation_report(conv_id, db, format='html')
    with open('test_report.html', 'w', encoding='utf-8') as f:
        f.write(html_report)
    print("HTML report saved to test_report.html")
    
    # Generate JSON report
    json_report = generate_conversation_report(conv_id, db, format='json')
    with open('test_report.json', 'w', encoding='utf-8') as f:
        f.write(json_report)
    print("JSON report saved to test_report.json")
    
    # Export CSV
    export_to_csv(conv_id, db, 'test_report.csv')
    print("CSV report saved to test_report.csv")
else:
    print("No conversations found. Import one first!")
```

## Step 7: Test Analysis Features

```python
# test_analysis.py
from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from analyzers.persuasion_analyzer import PersuasionAnalyzer
from analyzers.statistics import calculate_pattern_distribution, generate_summary_statistics

db = DatabaseManager(DATABASE_PATH)
analyzer = PersuasionAnalyzer(db)

# Get all conversations
conversations = db.get_all_conversations()
if conversations:
    conv_id = conversations[0]['conversation_id']
    
    # Analyze persuasion
    analysis = analyzer.analyze_conversation_persuasion(conv_id)
    print("Persuasion Analysis:")
    print(f"  Total patterns: {analysis['total_patterns']}")
    print(f"  Persuasion intensity: {analysis['persuasion_intensity']:.2f}/100")
    print(f"  Average severity: {analysis['average_severity']:.2f}")
    print(f"  Pattern density: {analysis['pattern_density']:.2f} per 100 words")
    
    # Pattern distribution
    distribution = calculate_pattern_distribution(conv_id, db)
    print("\nPattern Distribution:")
    for pattern_type, count in distribution['counts'].items():
        percentage = distribution['percentages'][pattern_type]
        print(f"  {pattern_type}: {count} ({percentage:.1f}%)")
    
    # Detect strategies
    strategies = analyzer.detect_persuasion_strategies(conv_id)
    print("\nDetected Strategies:")
    for strategy in strategies:
        print(f"  - {strategy['strategy']}: {strategy['description']}")
else:
    print("No conversations found. Import one first!")
```

## Quick Test Checklist

- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Database initializes without errors
- [ ] Can import a conversation file
- [ ] Pattern detection works (finds patterns in test text)
- [ ] Can generate HTML report
- [ ] Can generate CSV export
- [ ] GUI launches and functions
- [ ] Analysis statistics calculate correctly
- [ ] Multiple pattern types are detected
- [ ] Severity scores are calculated

## Troubleshooting

### Issue: NLTK data not found
**Solution:** Run this in Python:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

### Issue: Database errors
**Solution:** Delete `database/dark_patterns.db` and let it recreate

### Issue: Import errors
**Solution:** Make sure you're running from the project root directory

### Issue: GUI doesn't open
**Solution:** Install tkinter: `sudo apt-get install python3-tk` (Linux) or it should be included with Python on Windows/Mac

## Expected Test Results

When testing with the sample conversation above, you should detect:
- **Urgency patterns**: "act now", "limited time"
- **Scarcity patterns**: "only 3 left"
- **Social proof patterns**: "everyone", "thousands"
- **Authority patterns**: "experts", "studies show"
- **Emotional manipulation**: "imagine", "regret"

The total persuasion score should be > 20, and you should see multiple HIGH severity patterns.
