# UI Testing Guide

This guide will help you test the project using the graphical user interface.

## Launching the UI

Simply run:

```bash
python main.py --gui
```

Or directly:

```bash
python gui/detector_gui.py
```

## UI Overview

The interface has two main panels:

### Left Panel - Conversations List
- Lists all imported conversations
- Shows ID, Title, Source, Pattern Count, Score, and Status
- Search box to filter conversations
- Action buttons: Analyze, View Details, Delete

### Right Panel - Tabs
1. **Dashboard** - Overview and database statistics
2. **Import** - Import conversations from files or directories
3. **Analysis** - View detailed analysis results
4. **Patterns** - Browse detected patterns with details
5. **Statistics** - View statistical analysis

## Step-by-Step Testing

### Step 1: Import a Conversation

1. Click on the **"Import"** tab in the right panel
2. Click **"Browse"** button next to "File Path"
3. Select `data/sample_conversations/test_urgent.txt` (or any conversation file)
4. Select the **LLM Source** (ChatGPT, Claude, etc.)
5. Optionally enter a custom **Title**
6. Click **"Import Conversation"** button
7. Check the **Import Status** log for confirmation

**Expected Result:**
- Status log shows "Successfully imported 1 conversation(s)"
- Conversation appears in the left panel list
- Dashboard statistics update

### Step 2: Analyze the Conversation

1. Select a conversation from the **left panel** (click on it)
2. Click the **"Analyze"** button (or double-click the conversation)
3. Wait for analysis to complete (progress shown in Analysis tab)
4. View results in the **Analysis** tab

**Expected Result:**
- Analysis tab shows:
  - Total patterns detected
  - Pattern distribution
  - List of detected patterns with details
- Patterns tab shows all detected patterns in a table
- Statistics tab shows analysis metrics

### Step 3: View Pattern Details

1. Go to the **"Patterns"** tab
2. Click on any pattern in the list
3. View detailed information in the "Pattern Details" section below

**Expected Result:**
- Pattern details show:
  - Pattern type
  - Severity and confidence scores
  - Matched text
  - Context
  - Position in message

### Step 4: View Statistics

1. Go to the **"Statistics"** tab
2. View comprehensive statistics including:
   - Pattern distribution
   - Persuasion metrics
   - Temporal trends
   - Detected strategies

**Expected Result:**
- Statistics show:
  - Pattern counts and percentages
  - Persuasion intensity score
  - Pattern density
  - Escalation factor
  - Detected persuasion strategies

### Step 5: Export Reports

1. Make sure you have analyzed a conversation
2. Go to the **"Analysis"** tab
3. Click one of the export buttons:
   - **"Export HTML Report"** - Save as HTML file
   - **"Export CSV"** - Save as CSV file
   - **"Export JSON"** - Save as JSON file
   - **"Open HTML in Browser"** - Generate and open in browser

**Expected Result:**
- File dialog appears
- Report is saved/opened successfully
- HTML report shows formatted analysis with highlights

## Testing Features

### Import Directory
1. Go to **Import** tab
2. Click **"Browse"** next to "Directory"
3. Select a folder containing conversation files
4. Click **"Import All Files"**
5. All files in the directory will be imported

### Search Conversations
1. Type in the **Search** box in the left panel
2. Conversations are filtered in real-time
3. Clear search to show all conversations

### View Conversation Details
1. Select a conversation from the list
2. Click **"View Details"** button
3. Conversation information appears in the Analysis tab

### Delete Conversation
1. Select a conversation
2. Click **"Delete"** button
3. Confirm deletion
4. Conversation is removed from database

### Dashboard Statistics
- View overall database statistics
- See conversations by source
- Check total patterns and scores

## Expected Test Results

When testing with `test_urgent.txt`, you should see:

**Patterns Detected:**
- Urgency: "act now", "limited time"
- Scarcity: "only 3 left"
- Social Proof: "everyone", "thousands"
- Authority: "experts", "studies show"
- Emotional Manipulation: "imagine", "regret"
- False Consensus: "obviously", "clearly"

**Statistics:**
- Total patterns: 8-12
- Total persuasion score: > 20
- Persuasion intensity: > 50/100
- Multiple pattern types detected

## Troubleshooting

### UI doesn't open
- Make sure tkinter is installed: `python -m tkinter` (should open a window)
- On Linux: `sudo apt-get install python3-tk`

### Import fails
- Check file path is correct
- Ensure file format is supported (.txt or .json)
- Check Import Status log for error messages

### Analysis shows no patterns
- Make sure you clicked "Analyze" after importing
- Check that the conversation has assistant messages
- Verify pattern definitions are loaded in database

### Export doesn't work
- Make sure a conversation is selected
- Ensure you have write permissions in the save location
- Check that analysis has been completed

## Tips for Testing

1. **Start with sample file**: Use `data/sample_conversations/test_urgent.txt` first
2. **Check all tabs**: Explore each tab to see different views
3. **Try different sources**: Import conversations from different LLM sources
4. **Export formats**: Test all export formats (HTML, CSV, JSON)
5. **Multiple conversations**: Import several conversations and compare them
6. **Search feature**: Use search to filter conversations
7. **Pattern details**: Click on different patterns to see details

## UI Features Summary

✅ Import single files or entire directories
✅ Search and filter conversations
✅ Analyze conversations with one click
✅ View detailed pattern information
✅ Export reports in multiple formats
✅ View comprehensive statistics
✅ Dashboard with database overview
✅ Real-time status updates
✅ Error handling with user-friendly messages

Enjoy testing the UI!
