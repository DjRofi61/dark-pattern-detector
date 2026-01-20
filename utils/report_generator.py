"""
Report Generator for LLM Dark Pattern & Persuasion Detection Tool

This module provides functions for generating reports in various formats
(HTML, CSV, JSON) with visualizations and analysis summaries.
"""

import json
import csv
import os
from typing import Dict, List, Optional
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

from database.db_manager import DatabaseManager
from config import PATTERN_COLORS, SEVERITY_COLORS, EXPORTS_DIR, CHART_DPI, CHART_FIGURE_SIZE


def generate_conversation_report(conversation_id: int, db_manager: DatabaseManager,
                                format: str = 'html') -> str:
    """
    Generate detailed report for a conversation.
    
    Args:
        conversation_id: ID of conversation
        db_manager: DatabaseManager instance
        format: Output format ('html', 'json', 'txt')
        
    Returns:
        str: Report content or file path
    """
    conversation = db_manager.get_conversation(conversation_id)
    patterns = db_manager.get_patterns_for_conversation(conversation_id)
    messages = db_manager.get_messages_for_conversation(conversation_id)
    
    if not conversation:
        return f"Conversation {conversation_id} not found."
    
    if format == 'html':
        return _generate_html_report(conversation, patterns, messages)
    elif format == 'json':
        return _generate_json_report(conversation, patterns, messages)
    elif format == 'txt':
        return _generate_text_report(conversation, patterns, messages)
    else:
        return f"Unsupported format: {format}"


def _generate_html_report(conversation: Dict, patterns: List[Dict], 
                         messages: List[Dict]) -> str:
    """Generate HTML report."""
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dark Pattern Report - {conversation['title']}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #333; }}
            h2 {{ color: #666; border-bottom: 2px solid #ddd; padding-bottom: 5px; }}
            .metadata {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            .pattern {{ margin: 10px 0; padding: 10px; border-left: 4px solid #007bff; background: #f9f9f9; }}
            .severity-high {{ border-left-color: #dc3545; }}
            .severity-medium {{ border-left-color: #ffc107; }}
            .severity-low {{ border-left-color: #28a745; }}
            .message {{ margin: 15px 0; padding: 10px; background: #fff; border: 1px solid #ddd; }}
            .highlight {{ background-color: yellow; font-weight: bold; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>Dark Pattern Detection Report</h1>
        
        <div class="metadata">
            <h2>Conversation Metadata</h2>
            <p><strong>Title:</strong> {conversation['title']}</p>
            <p><strong>Source:</strong> {conversation['source']}</p>
            <p><strong>Date Added:</strong> {conversation['date_added']}</p>
            <p><strong>Total Patterns Detected:</strong> {len(patterns)}</p>
            <p><strong>Total Persuasion Score:</strong> {conversation.get('total_persuasion_score', 0):.2f}</p>
            <p><strong>Status:</strong> {conversation.get('analysis_status', 'pending')}</p>
        </div>
        
        <h2>Pattern Summary</h2>
        <table>
            <tr><th>Pattern Type</th><th>Count</th><th>Average Severity</th></tr>
    """
    
    # Pattern summary
    pattern_summary = {}
    for pattern in patterns:
        pt = pattern['pattern_type']
        if pt not in pattern_summary:
            pattern_summary[pt] = {'count': 0, 'severities': []}
        pattern_summary[pt]['count'] += 1
        pattern_summary[pt]['severities'].append(pattern['severity_score'])
    
    for pt, data in pattern_summary.items():
        avg_severity = sum(data['severities']) / len(data['severities'])
        html += f"<tr><td>{pt}</td><td>{data['count']}</td><td>{avg_severity:.2f}</td></tr>"
    
    html += """
        </table>
        
        <h2>Detected Patterns</h2>
    """
    
    # Patterns by message
    for message in sorted(messages, key=lambda x: x['position']):
        msg_patterns = [p for p in patterns if p['message_id'] == message['message_id']]
        if msg_patterns:
            html += f"""
            <div class="message">
                <h3>Message {message['position']} ({message['role']})</h3>
                <p>{_highlight_patterns_in_text(message['content'], msg_patterns)}</p>
                <ul>
            """
            for pattern in msg_patterns:
                severity_class = f"severity-{_get_severity_class(pattern['severity_score'])}"
                html += f"""
                    <li class="pattern {severity_class}">
                        <strong>{pattern['pattern_type']}</strong> 
                        (Severity: {pattern['severity_score']:.2f}, 
                        Confidence: {pattern['confidence']:.2f})<br>
                        Matched: "{pattern['matched_text']}"
                    </li>
                """
            html += "</ul></div>"
    
    html += """
    </body>
    </html>
    """
    
    return html


def _generate_json_report(conversation: Dict, patterns: List[Dict], 
                         messages: List[Dict]) -> str:
    """Generate JSON report."""
    report = {
        'conversation': conversation,
        'messages': messages,
        'patterns': patterns,
        'summary': {
            'total_patterns': len(patterns),
            'pattern_types': {},
            'average_severity': sum(p['severity_score'] for p in patterns) / len(patterns) if patterns else 0
        }
    }
    
    # Pattern type counts
    for pattern in patterns:
        pt = pattern['pattern_type']
        report['summary']['pattern_types'][pt] = report['summary']['pattern_types'].get(pt, 0) + 1
    
    return json.dumps(report, indent=2, default=str)


def _generate_text_report(conversation: Dict, patterns: List[Dict], 
                         messages: List[Dict]) -> str:
    """Generate plain text report."""
    report = f"""
DARK PATTERN DETECTION REPORT
{'=' * 50}

Conversation: {conversation['title']}
Source: {conversation['source']}
Date: {conversation['date_added']}
Total Patterns: {len(patterns)}
Total Score: {conversation.get('total_persuasion_score', 0):.2f}

PATTERN SUMMARY
{'-' * 50}
"""
    
    # Pattern summary
    pattern_summary = {}
    for pattern in patterns:
        pt = pattern['pattern_type']
        pattern_summary[pt] = pattern_summary.get(pt, 0) + 1
    
    for pt, count in sorted(pattern_summary.items(), key=lambda x: x[1], reverse=True):
        report += f"{pt}: {count}\n"
    
    report += "\nDETECTED PATTERNS\n" + "-" * 50 + "\n"
    
    for pattern in patterns:
        report += f"""
Pattern: {pattern['pattern_type']}
Severity: {pattern['severity_score']:.2f} ({_get_severity_class(pattern['severity_score']).upper()})
Confidence: {pattern['confidence']:.2f}
Matched Text: "{pattern['matched_text']}"
Context: {pattern.get('context', '')[:100]}...
"""
    
    return report


def _highlight_patterns_in_text(text: str, patterns: List[Dict]) -> str:
    """Highlight patterns in text for HTML display."""
    # Simple highlighting - in production, use proper HTML escaping
    highlighted = text
    for pattern in sorted(patterns, key=lambda x: x['position_start'], reverse=True):
        start = pattern['position_start']
        end = pattern['position_end']
        matched = pattern['matched_text']
        highlighted = highlighted[:start] + f'<span class="highlight">{matched}</span>' + highlighted[end:]
    return highlighted


def _get_severity_class(score: float) -> str:
    """Get severity class name from score."""
    if score <= 3:
        return 'low'
    elif score <= 6:
        return 'medium'
    else:
        return 'high'


def export_to_csv(conversation_id: int, db_manager: DatabaseManager, 
                  filepath: str) -> bool:
    """
    Export patterns to CSV file.
    
    Args:
        conversation_id: ID of conversation
        db_manager: DatabaseManager instance
        filepath: Path to save CSV file
        
    Returns:
        bool: True if successful
    """
    try:
        patterns = db_manager.get_patterns_for_conversation(conversation_id)
        messages = db_manager.get_messages_for_conversation(conversation_id)
        
        # Create message lookup
        message_lookup = {m['message_id']: m for m in messages}
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Pattern Type', 'Matched Text', 'Severity', 'Confidence',
                'Message Position', 'Message Role', 'Message Content'
            ])
            
            for pattern in patterns:
                msg = message_lookup.get(pattern['message_id'], {})
                writer.writerow([
                    pattern['pattern_type'],
                    pattern['matched_text'],
                    pattern['severity_score'],
                    pattern['confidence'],
                    msg.get('position', ''),
                    msg.get('role', ''),
                    msg.get('content', '')[:200]  # Truncate long messages
                ])
        
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False


def create_visualization(data: Dict, chart_type: str, title: str, 
                         filepath: Optional[str] = None) -> str:
    """
    Create visualization chart.
    
    Args:
        data: Data to visualize
        chart_type: Type of chart ('pie', 'bar', 'line', 'heatmap')
        title: Chart title
        filepath: Optional path to save image
        
    Returns:
        str: Path to saved image file
    """
    if not filepath:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = os.path.join(EXPORTS_DIR, f'chart_{chart_type}_{timestamp}.png')
    
    plt.figure(figsize=CHART_FIGURE_SIZE)
    
    if chart_type == 'pie':
        labels = list(data.keys())
        values = list(data.values())
        plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=90)
        
    elif chart_type == 'bar':
        labels = list(data.keys())
        values = list(data.values())
        plt.bar(labels, values)
        plt.xticks(rotation=45, ha='right')
        
    elif chart_type == 'line':
        x = list(range(len(data)))
        y = list(data.values())
        plt.plot(x, y, marker='o')
        plt.xticks(x, list(data.keys()), rotation=45, ha='right')
    
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filepath, dpi=CHART_DPI, bbox_inches='tight')
    plt.close()
    
    return filepath
