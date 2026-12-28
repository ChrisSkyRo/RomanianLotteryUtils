"""Load a system file (rows of 6 positions, 1-12).

Accepts a Python list of lists, an X/. table, or plain rows of numbers.
"""
import ast
import re


def load_system(filename="test_system.txt"):
    with open(filename, 'r') as f:
        content = f.read()

    # Try to parse as Python list - look for any list pattern
    try:
        # Find any list of lists pattern
        # This matches: [ [1,2,3,4,5,6], [1,2,3,7,8,9], ... ]
        pattern_match = re.search(r'\[\s*\[.*?\]\s*\]', content, re.DOTALL)
        if pattern_match:
            pattern_str = pattern_match.group(0)
            pattern = ast.literal_eval(pattern_str)
            # Validate each row has 6 numbers
            for row in pattern:
                if len(row) != 6:
                    raise ValueError(f"Each row must have exactly 6 numbers. Found: {row}")
                if not all(1 <= n <= 12 for n in row):
                    raise ValueError(f"All numbers must be between 1 and 12. Found: {row}")
            return pattern
    except Exception as e:
        print(f"Debug: Python list parsing failed: {e}")
        pass

    # Try to parse as table format (X and .)
    lines = [line.strip() for line in content.split('\n') 
            if line.strip() and not line.strip().startswith('#') and not line.strip().startswith('//')]

    pattern = []
    for line in lines:
        # Remove any leading row numbers (e.g., "1.     |")
        if '|' in line:
            parts = line.split('|')
            # Find the part with X and .
            for part in parts:
                if 'X' in part or '.' in part or any(c.isdigit() for c in part):
                    line = part
                    break

        # Check if line contains numbers
        nums = re.findall(r'\d+', line)
        if len(nums) == 6:
            # Found 6 numbers - this is a valid row
            row = [int(n) for n in nums]
            if all(1 <= n <= 12 for n in row):
                pattern.append(row)
                continue

        # Look for X characters (table format)
        x_positions = []
        for i, char in enumerate(''.join(line.split())):
            if char == 'X' or char == 'x':
                x_positions.append(i + 1)  # 1-indexed positions

        # If we found exactly 6 X's, this is a valid row
        if len(x_positions) == 6:
            pattern.append(x_positions)
            continue

        # Try splitting by spaces/commas and parsing numbers
        # Remove brackets, parentheses, etc.
        clean_line = re.sub(r'[\[\]\(\)\{\}]', '', line)
        # Split by commas, spaces, or tabs
        parts = re.split(r'[,;\s]+', clean_line)
        parts = [p for p in parts if p.strip()]

        if len(parts) == 6:
            try:
                row = [int(p) for p in parts]
                if all(1 <= n <= 12 for n in row):
                    pattern.append(row)
                    continue
            except:
                pass

    # Validate the pattern
    if not pattern:
        raise ValueError("Could not parse pattern from file. Please ensure the file contains a valid pattern.")

    # Verify all rows have 6 numbers
    valid_rows = []
    for row in pattern:
        if len(row) == 6 and all(1 <= n <= 12 for n in row):
            valid_rows.append(row)
        else:
            print(f"Warning: Skipping invalid row: {row}")

    if not valid_rows:
        raise ValueError("No valid rows found in pattern file. Each row must have exactly 6 numbers between 1-12.")

    return valid_rows
