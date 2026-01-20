# Quick Start Guide - LLM Dark Pattern Detector

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Step 1: Install Dependencies

Open a terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

**Note for Windows users:** If you get permission errors, try:
```bash
python -m pip install -r requirements.txt
```

## Step 2: Download NLTK Data (if needed)

The first time you run the project, NLTK may need to download data. Run this once:

```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

Or it will download automatically on first run.

## Step 3: Run the Project

You have **3 ways** to run the project:

### Option A: GUI (Recommended for Testing) 🖥️

**Easiest way to test the project:**

```bash
python main.py --gui
```

Or use the simple launcher:

```bash
python run_gui.py
```

**What you'll see:**
- A graphical interface opens
- Left panel: List of conversations
- Right panel: Tabs for Import, Analysis, Patterns, Statistics

**Quick test in GUI:**
1. Click **"Import"** tab
2. Click **"Browse"** → Select `data/sample_conversations/test_urgent.txt`
3. Select source (ChatGPT) → Click **"Import Conversation"**
4. Select the conversation from left panel
5. Click **"Analyze"** button
6. View results in **"Analysis"** and **"Patterns"** tabs

### Option B: Command Line Interface 💻

**For quick operations:**

```bash
# 1. Import a conversation
python main.py --import data/sample_conversations/test_urgent.txt --source ChatGPT

# 2. List all conversations (to get the ID)
python main.py --list

# 3. Analyze a conversation (replace 1 with actual ID from step 2)
python main.py --analyze 1

# 4. Generate a report
python main.py --report 1 --report-format html --output report.html
```

**Or import and analyze in one step:**
```bash
python main.py --analyze-file data/sample_conversations/test_urgent.txt
```

### Option C: Python Scripts 🐍

**For automated testing:**

```bash
# Quick end-to-end test
python test_quick.py

# Pattern detection verification
python test_verification.py
```

## Step 4: First Run Checklist

When you first run the project:

✅ **Database is created automatically** - No setup needed!
- Location: `database/dark_patterns.db`
- Tables are created on first run
- Pattern definitions are loaded automatically

✅ **Sample data is available** - Test immediately!
- File: `data/sample_conversations/test_urgent.txt`
- Contains multiple dark patterns for testing

✅ **GUI launches** - If using `--gui` option
- Make sure tkinter is installed (usually included with Python)

## Common Commands Reference

### GUI Mode
```bash
python main.py --gui
python run_gui.py
python gui/detector_gui.py
```

### CLI Mode
```bash
# Import
python main.py --import <file> --source <ChatGPT|Claude|Gemini>

# Analyze
python main.py --analyze <conversation_id>
python main.py --analyze-file <file>

# List conversations
python main.py --list

# Generate report
python main.py --report <id> --report-format <html|json|txt> --output <file>
```

### Testing
```bash
python test_quick.py          # Full system test
python test_verification.py   # Pattern detection test
```

## Troubleshooting

### Issue: "Module not found" errors
**Solution:**
```bash
# Make sure you're in the project root directory
cd "Dark pattern detector"

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: NLTK data not found
**Solution:**
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### Issue: GUI doesn't open (tkinter error)
**Solution:**
- **Windows/Mac:** Usually included with Python
- **Linux:** Install tkinter:
  ```bash
  sudo apt-get install python3-tk
  ```

### Issue: Database errors
**Solution:**
```bash
# Delete and recreate database
rm database/dark_patterns.db  # Linux/Mac
del database\dark_patterns.db  # Windows

# Run again - database will be recreated
python main.py --gui
```

### Issue: Import fails
**Solution:**
- Check file path is correct
- Ensure file is `.txt` or `.json` format
- Check file encoding (should be UTF-8)

## Project Structure Quick Reference

```
Dark pattern detector/
├── main.py              # Main entry point
├── run_gui.py          # GUI launcher
├── requirements.txt    # Dependencies
├── config.py           # Configuration
│
├── gui/
│   └── detector_gui.py # GUI interface
│
├── database/
│   ├── db_manager.py   # Database operations
│   └── schema.sql     # Database schema
│
├── models/             # Data models
├── detectors/          # Pattern detection
├── analyzers/          # Analysis tools
├── utils/              # Utilities
│
└── data/
    └── sample_conversations/
        └── test_urgent.txt  # Sample test file
```

## Expected First Run Experience

1. **Run:** `python main.py --gui`
2. **See:** GUI window opens
3. **Import:** Sample conversation file
4. **Analyze:** Click analyze button
5. **View:** Results show 8-12 patterns detected
6. **Export:** Generate HTML report

## Next Steps

After successful first run:

1. ✅ **Test with your own conversations**
   - Export conversations from ChatGPT/Claude
   - Import them using the GUI

2. ✅ **Explore features**
   - Try different export formats
   - View statistics and patterns
   - Compare multiple conversations

3. ✅ **Review documentation**
   - `README.md` - Full project documentation
   - `UI_TESTING_GUIDE.md` - Detailed UI guide
   - `TESTING_GUIDE.md` - Testing procedures

## Getting Help

If you encounter issues:

1. Check the error message in the GUI status log
2. Review `TESTING_GUIDE.md` for troubleshooting
3. Verify all dependencies are installed
4. Check file paths and permissions

---

**Ready to start?** Run: `python main.py --gui` 🚀
