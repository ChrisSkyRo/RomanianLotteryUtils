import csv
from datetime import datetime
from collections import defaultdict

def load_draws_from_csv(filename):
    """Load draws from CSV file, preserving ALL rows including duplicates"""
    draws = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                date = row['Date'].strip()
                numbers = tuple(sorted([int(row[f'Num{i}']) for i in range(1, 7)]))
                draws.append((date, numbers))
    except Exception as e:
        print(f"Error reading {filename}: {e}")
    return draws

def load_draws_from_txt(filename):
    """Load draws from TXT file (historical_loto_numbers.txt format)"""
    draws = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('Historical') or line.startswith('Total') or line.startswith('Data'):
                    continue
                # Format: "DD.MM.YYYY: NN NN NN NN NN NN"
                parts = line.split(': ')
                if len(parts) == 2:
                    date_str = parts[0].strip()
                    # Convert from DD.MM.YYYY to YYYY-MM-DD
                    try:
                        day, month, year = date_str.split('.')
                        date = f"{year}-{month}-{day}"
                    except:
                        continue
                    
                    numbers_str = parts[1].strip().split()
                    if len(numbers_str) == 6:
                        try:
                            numbers = tuple(sorted([int(n) for n in numbers_str]))
                            draws.append((date, numbers))
                        except:
                            continue
    except Exception as e:
        print(f"Error reading {filename}: {e}")
    return draws

def compare_draws(csv_draws, txt_draws):
    """Compare two lists of draws and identify differences"""
    
    # Convert to sets for comparison
    csv_set = set(csv_draws)
    txt_set = set(txt_draws)
    
    # Draws in CSV but not in TXT
    csv_only = csv_set - txt_set
    
    # Draws in TXT but not in CSV
    txt_only = txt_set - csv_set
    
    # Group by date to check for multiple draws
    csv_by_date = defaultdict(list)
    txt_by_date = defaultdict(list)
    
    for date, numbers in csv_draws:
        csv_by_date[date].append(numbers)
    
    for date, numbers in txt_draws:
        txt_by_date[date].append(numbers)
    
    # Check dates with mismatched counts
    all_dates = set(csv_by_date.keys()) | set(txt_by_date.keys())
    mismatched_counts = []
    
    for date in sorted(all_dates):
        csv_count = len(csv_by_date.get(date, []))
        txt_count = len(txt_by_date.get(date, []))
        if csv_count != txt_count:
            mismatched_counts.append((date, csv_count, txt_count))
    
    return csv_only, txt_only, mismatched_counts

def main():
    print("=" * 80)
    print("LOTTO 6/49 DRAW COMPARISON")
    print("=" * 80)
    
    # Load data from both files
    print("\n📂 Loading CSV file...")
    csv_draws = load_draws_from_csv('historical_data.csv')
    print(f"   ✅ Loaded {len(csv_draws)} draws from CSV")
    
    print("\n📂 Loading TXT file...")
    txt_draws = load_draws_from_txt('historical_loto_numbers.txt')
    print(f"   ✅ Loaded {len(txt_draws)} draws from TXT")
    
    # Compare
    print("\n🔍 Comparing draws...")
    csv_only, txt_only, mismatched_counts = compare_draws(csv_draws, txt_draws)
    
    # Sort by date
    csv_only_sorted = sorted(csv_only, key=lambda x: x[0])
    txt_only_sorted = sorted(txt_only, key=lambda x: x[0])
    
    print("\n" + "=" * 80)
    print("📊 COMPARISON RESULTS")
    print("=" * 80)
    
    print(f"\n📊 CSV file has: {len(csv_draws)} draws")
    print(f"📊 TXT file has: {len(txt_draws)} draws")
    
    if csv_only_sorted:
        print(f"\n❌ Draws in CSV but NOT in TXT: {len(csv_only_sorted)}")
        print("-" * 40)
        # Group by date to show clearer
        csv_only_by_date = defaultdict(list)
        for date, numbers in csv_only_sorted:
            csv_only_by_date[date].append(numbers)
        
        for date in sorted(csv_only_by_date.keys())[:20]:
            for numbers in csv_only_by_date[date]:
                print(f"   {date}: {' '.join(f'{n:02d}' for n in numbers)}")
        if len(csv_only_sorted) > 20:
            print(f"   ... and {len(csv_only_sorted) - 20} more")
    
    if txt_only_sorted:
        print(f"\n❌ Draws in TXT but NOT in CSV: {len(txt_only_sorted)}")
        print("-" * 40)
        # Group by date to show clearer
        txt_only_by_date = defaultdict(list)
        for date, numbers in txt_only_sorted:
            txt_only_by_date[date].append(numbers)
        
        for date in sorted(txt_only_by_date.keys())[:20]:
            for numbers in txt_only_by_date[date]:
                print(f"   {date}: {' '.join(f'{n:02d}' for n in numbers)}")
        if len(txt_only_sorted) > 20:
            print(f"   ... and {len(txt_only_sorted) - 20} more")
    
    if mismatched_counts:
        print(f"\n⚠️ Dates with different number of draws:")
        print("-" * 40)
        for date, csv_count, txt_count in mismatched_counts[:20]:
            print(f"   {date}: CSV has {csv_count} draw(s), TXT has {txt_count} draw(s)")
        if len(mismatched_counts) > 20:
            print(f"   ... and {len(mismatched_counts) - 20} more")
    
    if not csv_only_sorted and not txt_only_sorted and not mismatched_counts:
        print("\n✅ Both files are identical! No missing or mismatched draws.")
    
    # Summary
    print("\n" + "=" * 80)
    print("📝 SUMMARY")
    print("=" * 80)
    print(f"Total draws in CSV:  {len(csv_draws)}")
    print(f"Total draws in TXT:  {len(txt_draws)}")
    print(f"Only in CSV:         {len(csv_only_sorted)}")
    print(f"Only in TXT:         {len(txt_only_sorted)}")
    print(f"Dates with different draw counts: {len(mismatched_counts)}")
    
    # Save results to file
    with open('comparison_results.txt', 'w', encoding='utf-8') as f:
        f.write("LOTTO 6/49 DRAW COMPARISON RESULTS\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Total draws in CSV:  {len(csv_draws)}\n")
        f.write(f"Total draws in TXT:  {len(txt_draws)}\n")
        f.write(f"Only in CSV:         {len(csv_only_sorted)}\n")
        f.write(f"Only in TXT:         {len(txt_only_sorted)}\n")
        f.write(f"Dates with different draw counts: {len(mismatched_counts)}\n\n")
        
        if csv_only_sorted:
            f.write("DRAWS ONLY IN CSV (missing from TXT):\n")
            f.write("-" * 40 + "\n")
            for date, numbers in sorted(csv_only_sorted, key=lambda x: x[0]):
                f.write(f"{date}: {' '.join(f'{n:02d}' for n in numbers)}\n")
            f.write("\n")
        
        if txt_only_sorted:
            f.write("DRAWS ONLY IN TXT (missing from CSV):\n")
            f.write("-" * 40 + "\n")
            for date, numbers in sorted(txt_only_sorted, key=lambda x: x[0]):
                f.write(f"{date}: {' '.join(f'{n:02d}' for n in numbers)}\n")
            f.write("\n")
        
        if mismatched_counts:
            f.write("DATES WITH DIFFERENT DRAW COUNTS:\n")
            f.write("-" * 40 + "\n")
            for date, csv_count, txt_count in mismatched_counts:
                f.write(f"{date}: CSV has {csv_count} draw(s), TXT has {txt_count} draw(s)\n")
    
    print(f"\n💾 Detailed results saved to: comparison_results.txt")

if __name__ == "__main__":
    main()
    