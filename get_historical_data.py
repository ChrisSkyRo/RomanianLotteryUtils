#!/usr/bin/env python3
import re
from datetime import datetime
import os
from pypdf import PdfReader


def find_first_html_date(html_data):
    if not html_data:
        return None
    
    def parse_date(date_str):
        try:
            return datetime.strptime(date_str, '%d.%m.%Y')
        except:
            try:
                return datetime.strptime(date_str, '%d-%b-%Y')
            except:
                return None
    
    dates = []
    for date_str, _ in html_data:
        parsed = parse_date(date_str)
        if parsed:
            dates.append(parsed)
    
    if dates:
        return min(dates)
    return None

def extract_simple(html_file_path):
    print(f"📄 Reading HTML file: {html_file_path}")
    
    data = []
    month_map = {
        'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
        'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
        'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
    }
    
    with open(html_file_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        date_match = re.search(r'(\d{2})-([A-Za-z]{3})-(\d{4})', line)
        
        if date_match:
            date_str = date_match.group(0)
            
            numbers = []
            j = i + 1
            while len(numbers) < 6 and j < len(lines):
                nums = re.findall(r'\b(\d{1,2})\b', lines[j])
                for num_str in nums:
                    try:
                        num = int(num_str)
                        if 1 <= num <= 49 and num not in numbers:
                            numbers.append(num)
                            if len(numbers) == 6:
                                break
                    except:
                        pass
                j += 1
            
            if len(numbers) == 6:
                numbers = tuple(numbers)
                try:
                    parts = date_str.split('-')
                    day = parts[0].zfill(2)
                    month = month_map.get(parts[1], parts[1])
                    year = parts[2]
                    formatted_date = f"{day}.{month}.{year}"
                    data.append((formatted_date, numbers))
                except:
                    data.append((date_str, numbers))
            
            i = j
        else:
            i += 1
    
    return data

def extract_from_pdf(pdf_file_path, stop_date=None):    
    print(f"📄 Reading PDF file: {pdf_file_path}")
    if stop_date:
        print(f"  Will stop at date: {stop_date.strftime('%d.%m.%Y')}")
    
    data = []
    
    try:
        reader = PdfReader(pdf_file_path)        
        full_text = ""
        for page in reader.pages:
            text = page.extract_text()
            full_text += text + "\n"
        
        date_pattern = r'(\d{1,2}/\d{1,2}/\d{4})'

        lines = full_text.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            date_match = re.search(date_pattern, line)
            
            if date_match:
                date_str = date_match.group(0)
                
                parts = date_str.split('/')
                if len(parts) == 3:
                    month = parts[0].zfill(2)
                    day = parts[1].zfill(2)
                    year = parts[2]
                    formatted_date = f"{day}.{month}.{year}"
                    
                    if stop_date:
                        try:
                            current_date = datetime.strptime(formatted_date, '%d.%m.%Y')
                            if current_date >= stop_date:
                                break
                        except:
                            pass
                    
                    numbers = []
                    
                    remaining = line[date_match.end():]
                    nums = re.findall(r'\b(\d{1,2})\b', remaining)
                    for num_str in nums:
                        try:
                            num = int(num_str)
                            if 1 <= num <= 49 and num not in numbers:
                                numbers.append(num)
                        except:
                            pass
                    
                    # If we don't have 6 numbers, check next lines
                    j = i + 1
                    while len(numbers) < 6 and j < len(lines):
                        nums = re.findall(r'\b(\d{1,2})\b', lines[j])
                        for num_str in nums:
                            try:
                                num = int(num_str)
                                if 1 <= num <= 49 and num not in numbers:
                                    numbers.append(num)
                                    if len(numbers) == 6:
                                        break
                            except:
                                pass
                        j += 1
                    
                    if len(numbers) == 6:
                        numbers = tuple(numbers)
                        data.append((formatted_date, numbers))
                
                i = j
            else:
                i += 1
    except Exception as e:
        print(f"  Error reading PDF: {e}")
        return []
    
    return data

def save_combined_data(html_data, pdf_data, output_file):
    all_data = html_data + pdf_data
    
    if not all_data:
        print("No data to save!")
        return False
    
    def parse_date_for_sort(date_str):
        try:
            return datetime.strptime(date_str, '%d.%m.%Y')
        except:
            try:
                return datetime.strptime(date_str, '%d-%b-%Y')
            except:
                return datetime(1900, 1, 1)
    
    all_data.sort(key=lambda x: parse_date_for_sort(x[0]))
    
    total_count = len(all_data)
    
    print("Data Summary")
    print(f"  - HTML records: {len(html_data)}")
    print(f"  - PDF records: {len(pdf_data)}")
    print(f"  - Total records: {total_count}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("Historical LOTO 6/49 Draw Numbers\n\n")
        f.write(f"Total draws: {total_count}\n")
        if all_data:
            f.write(f"Data range: {all_data[0][0]} to {all_data[-1][0]}\n\n")
        
        for date_str, numbers in all_data:
            numbers_str = ' '.join(f"{num:02d}" for num in numbers)
            f.write(f"{date_str}: {numbers_str}\n")
    
    print(f"✓ Saved {total_count} draws to {output_file}")
    
    return True

def main():
    output_file = "historical_loto_numbers.txt"
    html_file = "historical_loto_data/source1.html"
    html_data = []
    pdf_data = []
    
    if os.path.exists(html_file):
        html_data = extract_simple(html_file)
        print(f"  ✅ Extracted {len(html_data)} records from HTML")
    else:
        print(f"  ⚠ HTML file not found: {html_file}")
        return
    
    first_html_date = find_first_html_date(html_data)
    if first_html_date:
        print(f"  📅 First HTML date: {first_html_date.strftime('%d.%m.%Y')}")
    
    pdf_file = "historical_loto_data/source2.pdf"
    
    if os.path.exists(pdf_file):
        pdf_data = extract_from_pdf(pdf_file, first_html_date)
        print(f"  ✅ Extracted {len(pdf_data)} records from PDF (up to HTML start date)")
    else:
        print(f"  ⚠ PDF file not found: {pdf_file}")
    
    if html_data or pdf_data:
        save_combined_data(html_data, pdf_data, output_file)
        print(f"✅ Done! Output file: {os.path.abspath(output_file)}")
    else:
        print("\n❌ No data extracted from any source")

if __name__ == "__main__":
    main()
