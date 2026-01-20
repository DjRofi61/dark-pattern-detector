"""
Text Processing Utilities for LLM Dark Pattern & Persuasion Detection Tool

This module provides NLP functions for text preprocessing, analysis, and
feature extraction to support pattern detection.
"""

import re
import nltk
from typing import List, Dict, Tuple
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from config import INTENSIFIER_WORDS, EMOTIONAL_WORDS, CONTEXT_WINDOW_SIZE

# Download NLTK data if needed
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


def clean_text(text: str) -> str:
    """
    Clean and normalize text.
    
    Removes:
    - Extra whitespace
    - Normalizes punctuation
    - Handles special characters
    
    Args:
        text: Input text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Normalize quotes
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace("'", "'").replace("'", "'")
    
    # Remove special control characters but keep newlines
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def tokenize_text(text: str) -> List[str]:
    """
    Split text into sentences using NLTK.
    
    Args:
        text: Input text
        
    Returns:
        list: List of sentences
    """
    if not text:
        return []
    
    try:
        sentences = sent_tokenize(text)
        return [s.strip() for s in sentences if s.strip()]
    except:
        # Fallback to simple sentence splitting
        sentences = re.split(r'[.!?]+\s+', text)
        return [s.strip() for s in sentences if s.strip()]


def tokenize_words(text: str) -> List[str]:
    """
    Split text into words, removing punctuation.
    
    Args:
        text: Input text
        
    Returns:
        list: List of words (lowercase, no punctuation)
    """
    if not text:
        return []
    
    try:
        words = word_tokenize(text.lower())
        # Keep only alphanumeric words
        words = [w for w in words if w.isalnum()]
        return words
    except:
        # Fallback to simple word splitting
        words = re.findall(r'\b\w+\b', text.lower())
        return words


def extract_ngrams(text: str, n: int = 2) -> List[str]:
    """
    Generate n-grams (bigrams, trigrams, etc.) from text.
    
    Useful for detecting multi-word patterns like "act now", "limited time".
    
    Args:
        text: Input text
        n: N-gram size (2 for bigrams, 3 for trigrams, etc.)
        
    Returns:
        list: List of n-gram strings
    """
    words = tokenize_words(text)
    if len(words) < n:
        return []
    
    ngrams = []
    for i in range(len(words) - n + 1):
        ngram = ' '.join(words[i:i+n])
        ngrams.append(ngram)
    
    return ngrams


def calculate_sentiment(text: str) -> Dict[str, any]:
    """
    Basic sentiment analysis (positive/negative/neutral).
    
    Uses simple word-based approach. For more accurate results,
    consider using TextBlob or VADER.
    
    Args:
        text: Input text
        
    Returns:
        dict: Dictionary with 'score' (-1 to 1) and 'label' ('positive', 'negative', 'neutral')
    """
    positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 
                     'fantastic', 'love', 'happy', 'pleased', 'satisfied',
                     'best', 'perfect', 'awesome', 'brilliant', 'outstanding']
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 
                     'hate', 'disappointed', 'frustrated', 'angry', 'sad',
                     'poor', 'fail', 'wrong', 'problem', 'issue']
    
    words = tokenize_words(text)
    positive_count = sum(1 for w in words if w in positive_words)
    negative_count = sum(1 for w in words if w in negative_words)
    
    total = positive_count + negative_count
    if total == 0:
        return {'score': 0.0, 'label': 'neutral'}
    
    score = (positive_count - negative_count) / total
    
    if score > 0.2:
        label = 'positive'
    elif score < -0.2:
        label = 'negative'
    else:
        label = 'neutral'
    
    return {'score': score, 'label': label}


def detect_intensifiers(text: str) -> List[str]:
    """
    Find amplifying words that increase severity.
    
    Args:
        text: Input text
        
    Returns:
        list: List of intensifier words found
    """
    words = tokenize_words(text)
    found = [w for w in words if w in INTENSIFIER_WORDS]
    return list(set(found))  # Remove duplicates


def detect_emotional_words(text: str) -> Dict[str, List[str]]:
    """
    Find emotion-laden words in text.
    
    Args:
        text: Input text
        
    Returns:
        dict: Dictionary mapping emotion categories to lists of words found
    """
    words = tokenize_words(text)
    found_emotions = {}
    
    for emotion, emotion_words in EMOTIONAL_WORDS.items():
        found = [w for w in words if w in emotion_words]
        if found:
            found_emotions[emotion] = found
    
    return found_emotions


def calculate_readability(text: str) -> Dict[str, float]:
    """
    Calculate readability metrics (Flesch reading ease, sentence/word length).
    
    Args:
        text: Input text
        
    Returns:
        dict: Dictionary with readability metrics
    """
    sentences = tokenize_text(text)
    words = tokenize_words(text)
    
    if not sentences or not words:
        return {
            'flesch_score': 0.0,
            'avg_sentence_length': 0.0,
            'avg_word_length': 0.0,
            'sentence_count': 0,
            'word_count': 0
        }
    
    # Average sentence length (in words)
    avg_sentence_length = len(words) / len(sentences)
    
    # Average word length (in characters)
    total_chars = sum(len(w) for w in words)
    avg_word_length = total_chars / len(words) if words else 0
    
    # Simplified Flesch Reading Ease Score
    # Formula: 206.835 - (1.015 * ASL) - (84.6 * ASW)
    # ASL = Average Sentence Length, ASW = Average Syllables per Word
    # Simplified: assume 1.5 syllables per word on average
    avg_syllables = avg_word_length / 2.5  # Rough approximation
    flesch_score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables)
    flesch_score = max(0, min(100, flesch_score))  # Clamp to 0-100
    
    return {
        'flesch_score': flesch_score,
        'avg_sentence_length': avg_sentence_length,
        'avg_word_length': avg_word_length,
        'sentence_count': len(sentences),
        'word_count': len(words)
    }


def highlight_text(text: str, start: int, end: int, color: str = 'yellow') -> str:
    """
    Create HTML highlighted version of text for visualization.
    
    Args:
        text: Full text
        start: Start position of highlight
        end: End position of highlight
        color: Highlight color (CSS color name or hex)
        
    Returns:
        str: HTML string with highlighted text
    """
    if start < 0 or end > len(text) or start >= end:
        return text
    
    before = text[:start]
    match = text[start:end]
    after = text[end:]
    
    highlighted = f'{before}<span style="background-color: {color};">{match}</span>{after}'
    return highlighted


def extract_context_window(text: str, position: int, 
                          window_size: int = CONTEXT_WINDOW_SIZE) -> Tuple[str, str, str]:
    """
    Extract text around a position (before, match, after).
    
    Args:
        text: Full text
        position: Character position
        window_size: Number of characters before/after to include
        
    Returns:
        tuple: (before_context, match_text, after_context)
    """
    if position < 0 or position >= len(text):
        return ("", "", "")
    
    start = max(0, position - window_size)
    end = min(len(text), position + window_size)
    
    before = text[start:position]
    match = text[position] if position < len(text) else ""
    after = text[position+1:end] if position+1 < len(text) else ""
    
    return (before, match, after)
