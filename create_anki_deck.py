#!/usr/bin/env python3
"""
Script to create an Anki deck from interview questions JSON files.
"""

import json
import os
import genanki
from pathlib import Path

# Anki model for flashcards
MODEL = genanki.Model(
    'flashcard_model',
    'Interview Flashcard',
    fields=[
        {'name': 'Question'},
        {'name': 'Answer'},
        {'name': 'Explanation'},
        {'name': 'Category'},
    ],
    templates=[
        {
            'name': 'Card 1',
            'qfmt': '<div style="font-family: Arial; font-size: 20px;">{{Question}}</div><br><div style="color: #666; font-size: 14px;">Category: {{Category}}</div>',
            'afmt': '{{FrontSide}}<hr id="answer"><div style="font-family: Arial; font-size: 20px;"><b>{{Answer}}</b></div><br><div style="font-size: 16px; color: #444;"><i>Explanation:</i><br>{{Explanation}}</div>',
        },
    ],
)

def extract_questions_from_json(json_path):
    """Extract questions from a JSON file."""
    questions = []
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if 'questions' not in data:
            return questions
        
        for q in data['questions']:
            if 'prompt' not in q:
                continue
            
            question_text = q.get('prompt', {}).get('question', '')
            answers = q.get('prompt', {}).get('answers', [])
            correct_response = q.get('correct_response', [])
            explanation = q.get('prompt', {}).get('explanation', '')
            section = q.get('section', '')
            
            if not question_text or not answers:
                continue
            
            # Build the answer string from correct options
            answer_parts = []
            for idx in correct_response:
                if isinstance(idx, str) and idx.isalpha():
                    answer_idx = ord(idx.lower()) - ord('a')
                    if 0 <= answer_idx < len(answers):
                        answer_parts.append(answers[answer_idx])
            
            answer_text = ', '.join(answer_parts) if answer_parts else 'No correct answer provided'
            
            # Clean up HTML entities in explanation
            explanation = explanation.replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
            
            questions.append({
                'question': question_text,
                'answer': answer_text,
                'explanation': explanation,
                'category': section
            })
    
    except Exception as e:
        print(f"Error processing {json_path}: {e}")
    
    return questions

def create_anki_deck(output_path='interview_prep.apkg'):
    """Create an Anki deck from all JSON files."""
    base_dir = Path('extracted_content/tài liệu interviews mua từ udemy')
    
    # Create the deck
    deck = genanki.Deck(
        1234567890,
        'Interview Preparation'
    )
    
    total_questions = 0
    
    # Find all JSON files
    json_files = list(base_dir.rglob('*.json'))
    print(f"Found {len(json_files)} JSON files")
    
    for json_file in json_files:
        # Get category from parent folder name
        category = json_file.parent.name
        
        questions = extract_questions_from_json(json_file)
        
        for q in questions:
            note = genanki.Note(
                model=MODEL,
                fields=[
                    q['question'],
                    q['answer'],
                    q['explanation'],
                    q['category'] if q['category'] else category
                ]
            )
            deck.add_note(note)
            total_questions += 1
    
    # Write the deck to file
    genanki.Package(deck).write_to_file(output_path)
    print(f"Created Anki deck with {total_questions} cards: {output_path}")
    return total_questions

if __name__ == '__main__':
    create_anki_deck()
