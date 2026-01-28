"""
Main entry point for the Golf Analyzer application.
This file provides command-line interface functionality.
For GUI interface, run gui.py instead.
"""

from data_aggregator import GolfDataAggregator
import os


def main():
    """Command-line interface for golf analyzer"""
    # Create the aggregator - it will automatically load all CSV files from 'data' folder
    aggregator = GolfDataAggregator('data')
    
    if aggregator.all_swings is None or aggregator.all_swings.empty:
        print("No data loaded. Please check the data folder.")
        return
    
    # Get overall statistics
    aggregator.get_overall_statistics()
    
    # Analyze club gapping
    aggregator.analyze_club_gapping()
    
    # Get club-specific statistics
    print("\n" + "=" * 70)
    print("CLUB-BY-CLUB ANALYSIS")
    print("=" * 70)
    
    # List all available clubs
    print("\nAvailable club types:")
    for club in sorted(aggregator.club_data.keys()):
        print(f"- {club} ({len(aggregator.club_data[club])} swings)")
    
    # Analyze all clubs
    aggregator.get_club_statistics()
    
    # Create club comparison dashboard
    aggregator.create_club_dashboard()
    
    # Get club-specific improvement areas
    aggregator.get_club_improvement_areas()


if __name__ == "__main__":
    main()
