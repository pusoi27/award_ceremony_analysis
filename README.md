# Award Ceremony Analysis

A Python project to read CSV file(s) and determine what kind of prize students receive based on their performance.

## Awards

The system determines the following awards:

- **Welcome Prize**: Given to new students
- **Certificate of Recognition**: Given to students with good performance (80+ in at least one subject) who don't qualify for other awards
- **Math Achievement Award**: Given to students scoring 90+ in math
- **Reading Achievement Award**: Given to students scoring 90+ in reading
- **Medal for Math and Reading**: Given to students scoring 90+ in both subjects

## Usage

### Basic Usage

```bash
python award_analyzer.py students.csv
```

### Multiple Files

You can analyze multiple CSV files at once:

```bash
python award_analyzer.py file1.csv file2.csv file3.csv
```

## CSV File Format

The CSV file should have the following columns:

- `name`: Student name
- `math_score`: Math score (integer)
- `reading_score`: Reading score (integer)
- `is_new`: Whether the student is new (True/False)

### Example CSV

```csv
name,math_score,reading_score,is_new
Alice Johnson,95,88,False
Bob Smith,78,92,False
Charlie Brown,85,85,False
Diana Prince,45,50,True
```

## Installation

No external dependencies required. Uses Python 3 standard library only.

```bash
# Clone the repository
git clone https://github.com/pusoi27/award_ceremony_analysis.git
cd award_ceremony_analysis

# Run the analyzer
python award_analyzer.py students.csv
```

## Example Output

```
Reading file: students.csv

======================================================================
AWARD CEREMONY ANALYSIS RESULTS
======================================================================

Student: Alice Johnson
  Math Score: 95
  Reading Score: 88
  New Student: No
  Awards:
    - Math Achievement Award

Student: Diana Prince
  Math Score: 45
  Reading Score: 50
  New Student: Yes
  Awards:
    - Welcome Prize

======================================================================
Total students analyzed: 10
Students receiving awards: 8
======================================================================
```
