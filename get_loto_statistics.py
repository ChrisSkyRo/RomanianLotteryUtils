#!/usr/bin/env python3
"""
Lotto Data Analysis Script
Analyzes historical lotto draws and provides statistics and interactive queries
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys
from collections import defaultdict

class LottoAnalyzer:
    def __init__(self, csv_file):
        """Initialize the analyzer with data from CSV file."""
        self.df = pd.read_csv(csv_file)
        self.number_columns = ['Num1', 'Num2', 'Num3', 'Num4', 'Num5', 'Num6']
        
        # Convert Date column to datetime
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df['Year'] = self.df['Date'].dt.year
        
        # Extract all numbers for each draw and sort them
        self.all_numbers_unsorted = self.df[self.number_columns].values
        self.all_numbers = np.array([sorted(row) for row in self.all_numbers_unsorted])
        
        # Cache for performance
        self._number_frequencies = None
        self._yearly_frequencies = None
        self._position_diffs = None
        self._yearly_position_diffs = None
    
    def get_number_frequencies(self):
        """Calculate frequency of each number across all draws."""
        if self._number_frequencies is None:
            # Flatten all numbers and count
            all_nums = self.all_numbers.flatten()
            self._number_frequencies = pd.Series(all_nums).value_counts().sort_index()
        return self._number_frequencies
    
    def get_yearly_frequencies(self):
        """Calculate frequency of each number per year."""
        if self._yearly_frequencies is None:
            yearly_freq = {}
            for year in sorted(self.df['Year'].unique()):
                year_data = self.df[self.df['Year'] == year]
                year_nums = year_data[self.number_columns].values
                # Sort each row
                year_nums_sorted = np.array([sorted(row) for row in year_nums])
                year_nums_flat = year_nums_sorted.flatten()
                yearly_freq[year] = pd.Series(year_nums_flat).value_counts().sort_index()
            self._yearly_frequencies = yearly_freq
        return self._yearly_frequencies
    
    def get_position_differences(self):
        """Calculate differences between each consecutive position (1-2, 2-3, etc.)."""
        if self._position_diffs is None:
            diffs = {f'Pos{i}-{i+1}': [] for i in range(1, 6)}
            
            for row in self.all_numbers:
                for i in range(5):
                    diff = row[i+1] - row[i]
                    diffs[f'Pos{i+1}-{i+2}'].append(diff)
            
            self._position_diffs = diffs
        return self._position_diffs
    
    def get_yearly_position_differences(self):
        """Calculate differences between each consecutive position per year."""
        if self._yearly_position_diffs is None:
            yearly_diffs = {}
            
            for year in sorted(self.df['Year'].unique()):
                year_data = self.df[self.df['Year'] == year]
                year_nums = year_data[self.number_columns].values
                year_nums_sorted = np.array([sorted(row) for row in year_nums])
                
                diffs = {f'Pos{i}-{i+1}': [] for i in range(1, 6)}
                
                for row in year_nums_sorted:
                    for i in range(5):
                        diff = row[i+1] - row[i]
                        diffs[f'Pos{i+1}-{i+2}'].append(diff)
                
                yearly_diffs[year] = diffs
            self._yearly_position_diffs = yearly_diffs
        
        return self._yearly_position_diffs
    
    def get_average_difference(self):
        """Calculate average difference between consecutive numbers in each draw."""
        diffs = []
        for row in self.all_numbers:
            for i in range(len(row) - 1):
                diffs.append(row[i+1] - row[i])
        return np.mean(diffs) if diffs else 0
    
    def get_yearly_average_difference(self):
        """Calculate average difference between consecutive numbers per year."""
        yearly_diffs = {}
        for year in sorted(self.df['Year'].unique()):
            year_data = self.df[self.df['Year'] == year]
            year_nums = year_data[self.number_columns].values
            year_nums_sorted = np.array([sorted(row) for row in year_nums])
            diffs = []
            for row in year_nums_sorted:
                for i in range(len(row) - 1):
                    diffs.append(row[i+1] - row[i])
            yearly_diffs[year] = np.mean(diffs) if diffs else 0
        return yearly_diffs
    
    def get_evens_odds_stats(self):
        """Calculate average number of evens and odds per draw."""
        evens_counts = []
        odds_counts = []
        for row in self.all_numbers:
            evens = sum(1 for x in row if x % 2 == 0)
            odds = 6 - evens
            evens_counts.append(evens)
            odds_counts.append(odds)
        return {
            'avg_evens': np.mean(evens_counts),
            'avg_odds': np.mean(odds_counts)
        }
    
    def get_yearly_evens_odds_stats(self):
        """Calculate average number of evens and odds per year."""
        yearly_stats = {}
        for year in sorted(self.df['Year'].unique()):
            year_data = self.df[self.df['Year'] == year]
            year_nums = year_data[self.number_columns].values
            evens_counts = []
            for row in year_nums:
                evens = sum(1 for x in row if x % 2 == 0)
                evens_counts.append(evens)
            yearly_stats[year] = {
                'avg_evens': np.mean(evens_counts),
                'avg_odds': 6 - np.mean(evens_counts)
            }
        return yearly_stats
    
    def query_number_frequency(self, number):
        """Query how many times a specific number appeared."""
        freq = self.get_number_frequencies()
        return freq.get(number, 0)
    
    def query_yearly_frequency(self, number):
        """Query how many times a specific number appeared per year."""
        yearly = self.get_yearly_frequencies()
        result = {}
        for year, freq in yearly.items():
            result[year] = freq.get(number, 0)
        return result
    
    def query_avg_frequency(self):
        """Query average frequency of all numbers."""
        freq = self.get_number_frequencies()
        return freq.mean()
    
    def query_avg_yearly_frequency(self):
        """Query average frequency per year for all numbers."""
        yearly = self.get_yearly_frequencies()
        result = {}
        for year, freq in yearly.items():
            result[year] = freq.mean()
        return result
    
    def query_avg_consecutive_difference(self):
        """Query average difference between consecutive positions."""
        return self.get_average_difference()
    
    def query_avg_yearly_consecutive_difference(self):
        """Query average difference between consecutive positions per year."""
        return self.get_yearly_average_difference()
    
    def query_position_differences(self):
        """Query average difference for each consecutive position."""
        diffs = self.get_position_differences()
        result = {}
        for pos, diff_list in diffs.items():
            result[pos] = np.mean(diff_list) if diff_list else 0
        return result
    
    def query_yearly_position_differences(self):
        """Query average difference for each consecutive position per year."""
        yearly_diffs = self.get_yearly_position_differences()
        result = {}
        for year, diffs in yearly_diffs.items():
            result[year] = {}
            for pos, diff_list in diffs.items():
                result[year][pos] = np.mean(diff_list) if diff_list else 0
        return result
    
    def generate_statistics_file(self, output_file='loto_statistics.txt'):
        """Generate all statistics and write to file."""
        with open(output_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("LOTTO STATISTICS REPORT\n")
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")
            
            # Basic info
            f.write(f"Total draws analyzed: {len(self.df)}\n")
            f.write(f"Date range: {self.df['Date'].min()} to {self.df['Date'].max()}\n")
            f.write(f"Years covered: {sorted(self.df['Year'].unique())}\n\n")
            
            # Frequency of each number (sorted by frequency)
            f.write("=" * 80 + "\n")
            f.write("FREQUENCY OF EACH NUMBER (ALL DRAWS) - SORTED BY FREQUENCY\n")
            f.write("=" * 80 + "\n")
            freq = self.get_number_frequencies()
            
            # Sort by frequency (descending), then by number
            freq_sorted = freq.sort_values(ascending=False)
            for num, count in freq_sorted.items():
                f.write(f"Number {num:2d}: {count:4d} times\n")
            f.write("\n")
            
            # Frequency of each number (sorted by number)
            f.write("=" * 80 + "\n")
            f.write("FREQUENCY OF EACH NUMBER (ALL DRAWS) - SORTED BY NUMBER\n")
            f.write("=" * 80 + "\n")
            for num in range(1, 50):
                count = freq.get(num, 0)
                f.write(f"Number {num:2d}: {count:4d} times\n")
            f.write("\n")
            
            # Frequency per year (sorted by year)
            f.write("=" * 80 + "\n")
            f.write("FREQUENCY OF EACH NUMBER PER YEAR\n")
            f.write("=" * 80 + "\n")
            yearly_freq = self.get_yearly_frequencies()
            for year in sorted(yearly_freq.keys()):
                f.write(f"\nYear {year} (sorted by frequency):\n")
                freq_year = yearly_freq[year]
                # Sort by frequency (descending), then by number
                freq_year_sorted = freq_year.sort_values(ascending=False)
                for num, count in freq_year_sorted.items():
                    f.write(f"  Number {num:2d}: {count:2d} times\n")
                
                # Also show sorted by number for completeness
                f.write(f"\nYear {year} (sorted by number):\n")
                for num in range(1, 50):
                    count = freq_year.get(num, 0)
                    if count > 0:
                        f.write(f"  Number {num:2d}: {count:2d} times\n")
            f.write("\n")
            
            # Average difference between consecutive positions
            f.write("=" * 80 + "\n")
            f.write("AVERAGE DIFFERENCE BETWEEN CONSECUTIVE POSITIONS\n")
            f.write("=" * 80 + "\n")
            
            # Overall position differences
            pos_diffs = self.get_position_differences()
            f.write("Overall average differences by position:\n")
            for pos in ['Pos1-2', 'Pos2-3', 'Pos3-4', 'Pos4-5', 'Pos5-6']:
                diff_list = pos_diffs[pos]
                avg = np.mean(diff_list) if diff_list else 0
                f.write(f"  {pos}: {avg:.2f}\n")
            
            # Overall average (all positions combined)
            all_diffs = []
            for diff_list in pos_diffs.values():
                all_diffs.extend(diff_list)
            f.write(f"\nOverall average difference (all positions): {np.mean(all_diffs):.2f}\n\n")
            
            # Per year position differences
            f.write("Per year average differences by position:\n")
            yearly_pos_diffs = self.get_yearly_position_differences()
            for year in sorted(yearly_pos_diffs.keys()):
                f.write(f"\n  Year {year}:\n")
                for pos in ['Pos1-2', 'Pos2-3', 'Pos3-4', 'Pos4-5', 'Pos5-6']:
                    diff_list = yearly_pos_diffs[year][pos]
                    avg = np.mean(diff_list) if diff_list else 0
                    f.write(f"    {pos}: {avg:.2f}\n")
            f.write("\n")
            
            # Evens and odds
            f.write("=" * 80 + "\n")
            f.write("AVERAGE NUMBER OF EVENS AND ODDS\n")
            f.write("=" * 80 + "\n")
            evens_odds = self.get_evens_odds_stats()
            f.write(f"Overall average evens: {evens_odds['avg_evens']:.2f}\n")
            f.write(f"Overall average odds: {evens_odds['avg_odds']:.2f}\n\n")
            
            f.write("Per year:\n")
            yearly_eo = self.get_yearly_evens_odds_stats()
            for year in sorted(yearly_eo.keys()):
                f.write(f"  {year}: Evens={yearly_eo[year]['avg_evens']:.2f}, Odds={yearly_eo[year]['avg_odds']:.2f}\n")
            f.write("\n")
            
            f.write("=" * 80 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 80 + "\n")
        
        print(f"Statistics written to {output_file}")

    def run_interactive_query(self):
        """Run interactive query mode."""
        print("\n" + "=" * 60)
        print("LOTTO DATA QUERY INTERFACE")
        print("=" * 60)
        print("\nAvailable queries:")
        print("  1. How many times a number appeared")
        print("  2. How many times a number appeared per year")
        print("  3. Average frequency of all numbers")
        print("  4. Average frequency per year")
        print("  5. Average difference between consecutive positions (all positions combined)")
        print("  6. Average difference between consecutive positions per year (all positions combined)")
        print("  7. Average difference for each consecutive position (1-2, 2-3, etc.)")
        print("  8. Average difference for each consecutive position per year")
        print("  9. Top 10 most frequent numbers")
        print("  10. Top 10 least frequent numbers")
        print("  11. Exit")
        
        while True:
            print("\n" + "-" * 40)
            choice = input("Select query (1-11): ").strip()
            
            if choice == '11' or choice.lower() == 'exit':
                print("Exiting query interface.")
                break
            
            query_result = None
            query_description = ""
            
            if choice == '1':
                num = int(input("Enter number (1-49): ").strip())
                if 1 <= num <= 49:
                    result = self.query_number_frequency(num)
                    query_description = f"Frequency of number {num}"
                    query_result = f"Number {num} appeared {result} times in total."
                else:
                    print("Invalid number. Please enter a number between 1 and 49.")
                    continue
            
            elif choice == '2':
                num = int(input("Enter number (1-49): ").strip())
                if 1 <= num <= 49:
                    result = self.query_yearly_frequency(num)
                    query_description = f"Frequency of number {num} per year"
                    query_result = f"Number {num} appeared:\n"
                    for year, count in sorted(result.items()):
                        query_result += f"  {year}: {count} times\n"
                else:
                    print("Invalid number. Please enter a number between 1 and 49.")
                    continue
            
            elif choice == '3':
                result = self.query_avg_frequency()
                query_description = "Average frequency of all numbers"
                query_result = f"Average frequency: {result:.2f} occurrences per number"
            
            elif choice == '4':
                result = self.query_avg_yearly_frequency()
                query_description = "Average frequency per year"
                query_result = "Average frequency per year:\n"
                for year, avg in sorted(result.items()):
                    query_result += f"  {year}: {avg:.2f}\n"
            
            elif choice == '5':
                result = self.query_avg_consecutive_difference()
                query_description = "Average difference between consecutive positions (all positions combined)"
                query_result = f"Average difference: {result:.2f}"
            
            elif choice == '6':
                result = self.query_avg_yearly_consecutive_difference()
                query_description = "Average difference between consecutive positions per year (all positions combined)"
                query_result = "Average difference per year:\n"
                for year, avg in sorted(result.items()):
                    query_result += f"  {year}: {avg:.2f}\n"
            
            elif choice == '7':
                result = self.query_position_differences()
                query_description = "Average difference for each consecutive position"
                query_result = "Average differences by position:\n"
                for pos in ['Pos1-2', 'Pos2-3', 'Pos3-4', 'Pos4-5', 'Pos5-6']:
                    query_result += f"  {pos}: {result[pos]:.2f}\n"
            
            elif choice == '8':
                result = self.query_yearly_position_differences()
                query_description = "Average difference for each consecutive position per year"
                query_result = "Average differences by position per year:\n"
                for year in sorted(result.keys()):
                    query_result += f"\nYear {year}:\n"
                    for pos in ['Pos1-2', 'Pos2-3', 'Pos3-4', 'Pos4-5', 'Pos5-6']:
                        query_result += f"  {pos}: {result[year][pos]:.2f}\n"
            
            elif choice == '9':
                freq = self.get_number_frequencies()
                freq_sorted = freq.sort_values(ascending=False)
                query_description = "Top 10 most frequent numbers"
                query_result = "Top 10 most frequent numbers:\n"
                for i, (num, count) in enumerate(freq_sorted.head(10).items(), 1):
                    query_result += f"  {i}. Number {num:2d}: {count:3d} times\n"
            
            elif choice == '10':
                freq = self.get_number_frequencies()
                freq_sorted = freq.sort_values(ascending=True)
                query_description = "Top 10 least frequent numbers"
                query_result = "Top 10 least frequent numbers:\n"
                for i, (num, count) in enumerate(freq_sorted.head(10).items(), 1):
                    query_result += f"  {i}. Number {num:2d}: {count:3d} times\n"
            
            else:
                print("Invalid choice. Please select 1-11.")
                continue
            
            # Display result
            print("\n" + "=" * 40)
            print(f"Query: {query_description}")
            print("=" * 40)
            print(query_result)
            
            # Ask if user wants to save
            save = input("\nSave query result to file? [Y/n]: ").strip().lower()
            if save == '' or save == 'y' or save == 'yes':
                # Create queries directory if it doesn't exist
                os.makedirs('queries', exist_ok=True)
                
                # Generate filename with timestamp
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"queries/query_{timestamp}.txt"
                
                with open(filename, 'w') as f:
                    f.write("=" * 60 + "\n")
                    f.write(f"QUERY RESULT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"Query: {query_description}\n\n")
                    f.write(query_result)
                    f.write("\n\n" + "=" * 60 + "\n")
                
                print(f"Query result saved to {filename}")
            else:
                print("Query result not saved.")


def main():
    # Check if CSV file exists
    csv_file = 'historical_data.csv'
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found in current directory.")
        print("Please make sure the file is named 'historical_data.csv'")
        sys.exit(1)
    
    try:
        # Initialize analyzer
        analyzer = LottoAnalyzer(csv_file)
        
        # Generate statistics file
        analyzer.generate_statistics_file('loto_statistics.txt')
        
        # Run interactive query
        analyzer.run_interactive_query()
        
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
    