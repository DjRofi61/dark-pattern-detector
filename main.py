"""
Main Entry Point for LLM Dark Pattern & Persuasion Detection Tool

This module provides the command-line interface and GUI launcher.
"""

import argparse
import sys
import os
from database.db_manager import DatabaseManager
from config import DATABASE_PATH
from utils.file_loader import FileLoader
from detectors.pattern_detector import PatternDetector
from utils.report_generator import generate_conversation_report, export_to_csv
from analyzers.persuasion_analyzer import PersuasionAnalyzer


def initialize_database():
    """Initialize database and create tables if needed."""
    db = DatabaseManager(DATABASE_PATH)
    
    # Check if tables exist by trying to query
    try:
        db.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
    except:
        # Tables don't exist, create them
        print("Initializing database...")
        db.create_tables()
        db.initialize_pattern_definitions()
        print("Database initialized successfully!")
    
    return db


def import_conversation(filepath: str, source: str = 'Unknown'):
    """Import a conversation from file."""
    db = initialize_database()
    loader = FileLoader(db)
    
    print(f"Loading conversation from: {filepath}")
    
    if filepath.endswith('.json'):
        conversations = loader.load_chatgpt_export(filepath)
    elif filepath.endswith('.txt'):
        conv = loader.load_text_file(filepath, source=source)
        conversations = [conv]
    else:
        print(f"Unsupported file format: {filepath}")
        return None
    
    print(f"Imported {len(conversations)} conversation(s)")
    return conversations[0] if conversations else None


def analyze_conversation(conversation_id: int = None, filepath: str = None):
    """Analyze a conversation for dark patterns."""
    db = initialize_database()
    detector = PatternDetector(db)
    
    if filepath:
        # Import and analyze
        conv = import_conversation(filepath)
        if conv:
            analyzed = detector.analyze_conversation(conv)
            print(f"Analysis complete! Found {len(analyzed.detected_patterns)} patterns.")
            return analyzed
    elif conversation_id:
        # Load from database and analyze
        conv_data = db.get_conversation(conversation_id)
        if not conv_data:
            print(f"Conversation {conversation_id} not found.")
            return None
        
        # Reconstruct conversation object
        from models.conversation import Conversation
        from models.message import Message
        
        messages = [Message.from_dict(m) for m in conv_data['messages']]
        conv = Conversation(
            title=conv_data['title'],
            source=conv_data['source'],
            messages=messages,
            conversation_id=conv_data['conversation_id']
        )
        
        analyzed = detector.analyze_conversation(conv)
        print(f"Analysis complete! Found {len(analyzed.detected_patterns)} patterns.")
        return analyzed
    
    return None


def generate_report(conversation_id: int, format: str = 'html', output_file: str = None):
    """Generate a report for a conversation."""
    db = initialize_database()
    
    report = generate_conversation_report(conversation_id, db, format=format)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"Report saved to: {output_file}")
    else:
        print(report)
    
    return report


def list_conversations():
    """List all conversations in database."""
    db = initialize_database()
    conversations = db.get_all_conversations()
    
    if not conversations:
        print("No conversations found.")
        return
    
    print(f"\nFound {len(conversations)} conversation(s):\n")
    print(f"{'ID':<5} {'Title':<40} {'Source':<15} {'Patterns':<10} {'Score':<10}")
    print("-" * 90)
    
    for conv in conversations:
        patterns = db.get_patterns_for_conversation(conv['conversation_id'])
        print(f"{conv['conversation_id']:<5} {conv['title'][:38]:<40} "
              f"{conv['source']:<15} {len(patterns):<10} {conv.get('total_persuasion_score', 0):<10.2f}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='LLM Dark Pattern & Persuasion Detection Tool'
    )
    
    parser.add_argument('--import', dest='import_file', help='Import conversation from file')
    parser.add_argument('--analyze', type=int, help='Analyze conversation by ID')
    parser.add_argument('--analyze-file', help='Import and analyze file')
    parser.add_argument('--report', type=int, help='Generate report for conversation ID')
    parser.add_argument('--report-format', default='html', choices=['html', 'json', 'txt'],
                       help='Report format')
    parser.add_argument('--output', help='Output file path')
    parser.add_argument('--list', action='store_true', help='List all conversations')
    parser.add_argument('--source', default='Unknown', help='LLM source for imported files')
    parser.add_argument('--gui', action='store_true', help='Launch GUI')
    
    args = parser.parse_args()
    
    # Launch GUI
    if args.gui:
        try:
            from gui.detector_gui import launch_gui
            launch_gui()
        except ImportError:
            print("GUI not available. Install tkinter to use GUI mode.")
            sys.exit(1)
        return
    
    # List conversations
    if args.list:
        list_conversations()
        return
    
    # Import conversation
    if args.import_file:
        import_conversation(args.import_file, args.source)
        return
    
    # Analyze conversation
    if args.analyze:
        analyze_conversation(conversation_id=args.analyze)
        return
    
    if args.analyze_file:
        analyze_conversation(filepath=args.analyze_file)
        return
    
    # Generate report
    if args.report:
        output_file = args.output or f"report_{args.report}.{args.report_format}"
        generate_report(args.report, args.report_format, output_file)
        return
    
    # No arguments - show help
    parser.print_help()


if __name__ == '__main__':
    main()
