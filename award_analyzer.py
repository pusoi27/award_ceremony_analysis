#!/usr/bin/env python3
"""
Award Ceremony Analysis
Analyzes student performance data and determines appropriate awards.
"""

import csv
import sys


class AwardAnalyzer:
    """Analyzes student data and determines awards."""
    
    # Award thresholds
    MATH_ACHIEVEMENT_THRESHOLD = 90
    READING_ACHIEVEMENT_THRESHOLD = 90
    MEDAL_THRESHOLD = 90  # Both scores must meet this
    CERTIFICATE_THRESHOLD = 80  # At least one score meets this
    
    def __init__(self):
        self.students = []
    
    def read_csv(self, filepath):
        """Read student data from a CSV file."""
        try:
            with open(filepath, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Convert scores to integers and is_new to boolean
                    student = {
                        'name': row['name'],
                        'math_score': int(row['math_score']),
                        'reading_score': int(row['reading_score']),
                        'is_new': row['is_new'].lower() == 'true'
                    }
                    self.students.append(student)
            return True
        except FileNotFoundError:
            print(f"Error: File '{filepath}' not found.")
            return False
        except KeyError as e:
            print(f"Error: Missing required column {e} in CSV file.")
            return False
        except ValueError as e:
            print(f"Error: Invalid data format in CSV file: {e}")
            return False
    
    def determine_awards(self, student):
        """Determine what awards a student receives."""
        awards = []
        
        math_score = student['math_score']
        reading_score = student['reading_score']
        is_new = student['is_new']
        
        # Welcome prize for new students
        if is_new:
            awards.append("Welcome Prize")
        
        # Medal for excellence in both subjects
        if math_score >= self.MEDAL_THRESHOLD and reading_score >= self.MEDAL_THRESHOLD:
            awards.append("Medal for Math and Reading")
        
        # Individual subject achievement awards
        if math_score >= self.MATH_ACHIEVEMENT_THRESHOLD:
            awards.append("Math Achievement Award")
        
        if reading_score >= self.READING_ACHIEVEMENT_THRESHOLD:
            awards.append("Reading Achievement Award")
        
        # Certificate of recognition for good performance (but not achievement level)
        # Only given if no achievement awards or medals are received
        has_achievement_or_medal = any(
            award in ["Math Achievement Award", "Reading Achievement Award", 
                     "Medal for Math and Reading"] 
            for award in awards
        )
        if (math_score >= self.CERTIFICATE_THRESHOLD or 
            reading_score >= self.CERTIFICATE_THRESHOLD) and not has_achievement_or_medal:
            awards.append("Certificate of Recognition")
        
        return awards
    
    def analyze_all(self):
        """Analyze all students and return results."""
        results = []
        for student in self.students:
            awards = self.determine_awards(student)
            results.append({
                'name': student['name'],
                'math_score': student['math_score'],
                'reading_score': student['reading_score'],
                'is_new': student['is_new'],
                'awards': awards
            })
        return results
    
    def print_results(self, results):
        """Print analysis results in a readable format."""
        print("\n" + "="*70)
        print("AWARD CEREMONY ANALYSIS RESULTS")
        print("="*70 + "\n")
        
        for result in results:
            print(f"Student: {result['name']}")
            print(f"  Math Score: {result['math_score']}")
            print(f"  Reading Score: {result['reading_score']}")
            print(f"  New Student: {'Yes' if result['is_new'] else 'No'}")
            
            if result['awards']:
                print(f"  Awards:")
                for award in result['awards']:
                    print(f"    - {award}")
            else:
                print(f"  Awards: None")
            print()


def main():
    """Main entry point for the award analyzer."""
    if len(sys.argv) < 2:
        print("Usage: python award_analyzer.py <csv_file> [<csv_file2> ...]")
        print("\nExample: python award_analyzer.py students.csv")
        sys.exit(1)
    
    analyzer = AwardAnalyzer()
    
    # Read all provided CSV files
    for filepath in sys.argv[1:]:
        print(f"\nReading file: {filepath}")
        if not analyzer.read_csv(filepath):
            sys.exit(1)
    
    # Analyze and print results
    results = analyzer.analyze_all()
    analyzer.print_results(results)
    
    # Summary statistics
    total_students = len(results)
    students_with_awards = sum(1 for r in results if r['awards'])
    print("="*70)
    print(f"Total students analyzed: {total_students}")
    print(f"Students receiving awards: {students_with_awards}")
    print("="*70)


if __name__ == "__main__":
    main()
