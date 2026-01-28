import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import glob
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class GolfSessionAnalyzer:
    """Analyzer for individual golf sessions"""
    def __init__(self, filepath):
        self.filepath = filepath
        self.filename = Path(filepath).stem
        self.df = self._load_data()
        self.swings = self._get_swings_only()
        self.session_date = self._extract_date()
        self._normalize_club_types()
        
    def _load_data(self):
        """Load the CSV data, skipping header rows."""
        df = pd.read_csv(self.filepath, skiprows=2)  # Skip 2 lines
        numeric_columns = df.columns[3:].tolist()
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        return df
    
    def _get_swings_only(self):
        """Return only actual swing data (exclude summary rows)."""
        return self.df[~self.df['Club Type'].isin(['Average', 'Std. Dev.'])].copy()
    
    def _extract_date(self):
        """Try to extract date from filename or file metadata."""
        # This is a placeholder - adjust based on your file naming convention
        return self.filename
    
    def _normalize_club_types(self):
        """Normalize club types - treat 'ot' as unspecified."""
        if 'Club Type' in self.swings.columns:
            # Replace 'ot' with 'Unspecified'
            self.swings.loc[self.swings['Club Type'] == 'ot', 'Club Type'] = 'Unspecified'
            
            # Ensure club types are properly formatted
            self.swings['Club Type'] = self.swings['Club Type'].str.strip().str.capitalize()


class GolfDataAggregator:
    """Main class to aggregate and analyze multiple golf sessions"""
    
    CLUB_TYPES = ['Driver', 'Wood', '3-wood', '5-wood', '7-wood', 'Hybrid', '3-hybrid', '4-hybrid', 
                  'Iron', '4-iron', '5-iron', '6-iron', '7-iron', '8-iron', '9-iron', 'Pw', 'Gw', 'Sw', 'Lw', 'Unspecified']
    
    def __init__(self, data_folder='data'):
        """
        Initialize the aggregator with all CSV files in the specified folder.
        
        Parameters:
        data_folder (str): Path to folder containing CSV files
        """
        self.data_folder = data_folder
        self.sessions = {}
        self.all_swings = None
        self.club_data = {}  # Dictionary to store per-club data
        self.combined_stats = None
        
        # Load all CSV files
        self._load_all_sessions()
        
        # Organize data by club type
        if self.all_swings is not None:
            self._organize_by_club()
    
    def _load_all_sessions(self):
        """Load all CSV files from the data folder."""
        # Find all CSV files in the data folder
        csv_files = glob.glob(os.path.join(self.data_folder, '*.csv'))
        
        if not csv_files:
            print(f"⚠️ No CSV files found in '{self.data_folder}' folder")
            return
        
        print(f"Found {len(csv_files)} CSV files to analyze")
        print("-" * 50)
        
        all_swings_list = []
        
        for filepath in csv_files:
            try:
                session = GolfSessionAnalyzer(filepath)
                session_name = Path(filepath).stem
                self.sessions[session_name] = session
                
                # Add session identifier to swings
                session_swings = session.swings.copy()
                session_swings['Session'] = session_name
                session_swings['SessionDate'] = session.session_date
                all_swings_list.append(session_swings)
                
                print(f"✓ Loaded: {session_name} ({len(session.swings)} swings)")
                
            except Exception as e:
                print(f"✗ Error loading {filepath}: {e}")
        
        # Combine all swings
        if all_swings_list:
            self.all_swings = pd.concat(all_swings_list, ignore_index=True)
            print(f"\n📊 Total swings loaded: {len(self.all_swings)}")
        else:
            print("No valid data loaded")
    
    def _organize_by_club(self):
        """Organize swing data by club type."""
        if 'Club Type' not in self.all_swings.columns:
            print("⚠️ No 'Club Type' column found in data")
            return
        
        # Get unique club types from data
        unique_clubs = self.all_swings['Club Type'].unique()
        
        # Create dictionary of dataframes for each club type
        for club in unique_clubs:
            club_data = self.all_swings[self.all_swings['Club Type'] == club].copy()
            self.club_data[club] = club_data
        
        # Print summary
        print("\n📋 SWINGS BY CLUB TYPE")
        print("-" * 50)
        for club, data in self.club_data.items():
            print(f"{club}: {len(data)} swings")
    
    def get_overall_statistics(self):
        """Calculate comprehensive statistics across all sessions."""
        if self.all_swings is None or self.all_swings.empty:
            print("No data available")
            return None
        
        print("\n" + "=" * 70)
        print("COMPREHENSIVE GOLF STATISTICS - ALL SESSIONS COMBINED")
        print("=" * 70)
        
        stats = {}
        
        # 1. BASIC STATISTICS
        print("\n📈 OVERALL PERFORMANCE METRICS")
        print("-" * 50)
        
        key_metrics = {
            'Carry Distance': 'yards',
            'Total Distance': 'yards',
            'Ball Speed': 'mph',
            'Club Speed': 'mph',
            'Smash Factor': 'ratio',
            'Launch Angle': 'degrees',
            'Spin Rate': 'rpm',
            'Apex': 'yards'
        }
        
        for metric, unit in key_metrics.items():
            if metric in self.all_swings.columns:
                data = self.all_swings[metric].dropna()
                if len(data) > 0:
                    stats[metric] = {
                        'mean': data.mean(),
                        'median': data.median(),
                        'std': data.std(),
                        'min': data.min(),
                        'max': data.max(),
                        'range': data.max() - data.min()
                    }
                    
                    print(f"\n{metric}:")
                    print(f"  Average: {stats[metric]['mean']:.1f} {unit}")
                    print(f"  Median:  {stats[metric]['median']:.1f} {unit}")
                    print(f"  Std Dev: {stats[metric]['std']:.1f} {unit}")
                    print(f"  Range:   {stats[metric]['min']:.1f} - {stats[metric]['max']:.1f} {unit}")
        
        self.combined_stats = stats
        return stats
    
    def get_club_statistics(self, club_type=None):
        """
        Get statistics for a specific club type or all clubs.
        
        Parameters:
        club_type (str): Club type to analyze, or None for all clubs
        """
        if club_type is not None and club_type not in self.club_data:
            print(f"⚠️ No data found for club type: '{club_type}'")
            return None
        
        if club_type:
            # Analyze specific club
            print(f"\n" + "=" * 70)
            print(f"CLUB ANALYSIS: {club_type.upper()}")
            print("=" * 70)
            
            club_df = self.club_data[club_type]
            self._analyze_club_data(club_df, club_type)
        else:
            # Analyze all clubs and create comparison
            self._compare_all_clubs()
    
    def _analyze_club_data(self, club_df, club_name):
        """Analyze data for a specific club."""
        if club_df.empty:
            print(f"No data available for {club_name}")
            return
        
        print(f"\n📊 {club_name}: {len(club_df)} swings")
        print("-" * 50)
        
        # 1. Basic metrics
        key_metrics = ['Carry Distance', 'Total Distance', 'Ball Speed', 'Club Speed', 'Smash Factor']
        
        for metric in key_metrics:
            if metric in club_df.columns:
                data = club_df[metric].dropna()
                if len(data) > 0:
                    print(f"\n{metric}:")
                    print(f"  Average: {data.mean():.1f}")
                    print(f"  Std Dev: {data.std():.1f}")
                    print(f"  Range:   {data.min():.1f} - {data.max():.1f}")
        
        # 2. Consistency analysis
        print("\n📈 Consistency Analysis:")
        if 'Carry Distance' in club_df.columns:
            cv = club_df['Carry Distance'].std() / club_df['Carry Distance'].mean() * 100
            print(f"  Distance Consistency (CV): {cv:.1f}%")
            if cv < 10:
                print(f"  ✓ EXCELLENT consistency")
            elif cv < 15:
                print(f"  ✓ GOOD consistency")
            else:
                print(f"  ⚠️ NEEDS WORK - high variability")
        
        # 3. Directional tendencies
        print("\n🎯 Directional Tendencies:")
        if 'Launch Direction' in club_df.columns:
            avg_direction = club_df['Launch Direction'].mean()
            bias = "RIGHT" if avg_direction > 3 else "LEFT" if avg_direction < -3 else "NEUTRAL"
            print(f"  Average direction: {avg_direction:.1f}° ({bias})")
        
        if 'Side Carry' in club_df.columns:
            avg_side = club_df['Side Carry'].mean()
            side_bias = "RIGHT" if avg_side > 10 else "LEFT" if avg_side < -10 else "NEUTRAL"
            print(f"  Average side carry: {avg_side:.1f} yards ({side_bias})")
        
        # 4. Strike quality
        print("\n💥 Strike Quality:")
        if 'Smash Factor' in club_df.columns:
            avg_smash = club_df['Smash Factor'].mean()
            poor_strikes = len(club_df[club_df['Smash Factor'] < 1.15])
            print(f"  Average smash factor: {avg_smash:.2f}")
            print(f"  Poor strikes: {poor_strikes}/{len(club_df)} ({poor_strikes/len(club_df)*100:.1f}%)")
            
            if avg_smash > 1.25:
                print(f"  ✓ EXCELLENT strike quality")
            elif avg_smash > 1.2:
                print(f"  ✓ GOOD strike quality")
            else:
                print(f"  ⚠️ NEEDS WORK - poor strike quality")
    
    def _compare_all_clubs(self):
        """Create a comparison of all club types."""
        print("\n" + "=" * 70)
        print("CLUB COMPARISON - ALL CLUB TYPES")
        print("=" * 70)
        
        if not self.club_data:
            print("No club data available")
            return
        
        # Create comparison dataframe
        comparison_data = []
        
        for club, data in self.club_data.items():
            if len(data) < 5:  # Skip clubs with too few swings
                continue
                
            club_stats = {
                'Club Type': club,
                'Swings': len(data),
                'Avg Distance': data['Carry Distance'].mean() if 'Carry Distance' in data.columns else np.nan,
                'Distance CV%': data['Carry Distance'].std() / data['Carry Distance'].mean() * 100 if 'Carry Distance' in data.columns else np.nan,
                'Avg Ball Speed': data['Ball Speed'].mean() if 'Ball Speed' in data.columns else np.nan,
                'Avg Smash': data['Smash Factor'].mean() if 'Smash Factor' in data.columns else np.nan,
                'Avg Direction': data['Launch Direction'].mean() if 'Launch Direction' in data.columns else np.nan
            }
            comparison_data.append(club_stats)
        
        # Create and display comparison table
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.sort_values(by='Avg Distance', ascending=False)
        
        # Format table
        pd.set_option('display.precision', 1)
        print("\n📋 CLUB PERFORMANCE COMPARISON")
        print(comparison_df.to_string(index=False))
        
        # Create visual comparison
        self._create_club_comparison_chart()
    
    def _create_club_comparison_chart(self):
        """Create visual comparison charts for all clubs."""
        if not self.club_data:
            return
        
        # Filter clubs with enough data
        valid_clubs = {club: data for club, data in self.club_data.items() if len(data) >= 5}
        
        if not valid_clubs:
            print("Not enough data for club comparison charts")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Club Comparison Analysis', fontsize=16, fontweight='bold')
        
        # 1. Distance Comparison
        ax1 = axes[0, 0]
        distance_data = []
        club_names = []
        
        for club, data in valid_clubs.items():
            if 'Carry Distance' in data.columns:
                distance_data.append(data['Carry Distance'].dropna())
                club_names.append(club)
        
        if distance_data:
            bp = ax1.boxplot(distance_data, patch_artist=True)
            ax1.set_xticklabels(club_names, rotation=45, ha='right')
            ax1.set_title('Carry Distance by Club Type')
            ax1.set_ylabel('Carry Distance (yards)')
            ax1.grid(True, alpha=0.3, axis='y')
        
        # 2. Smash Factor Comparison
        ax2 = axes[0, 1]
        smash_data = []
        
        for club in club_names:
            if 'Smash Factor' in valid_clubs[club].columns:
                smash_data.append(valid_clubs[club]['Smash Factor'].mean())
        
        if smash_data:
            bars = ax2.bar(club_names, smash_data)
            ax2.set_xticklabels(club_names, rotation=45, ha='right')
            ax2.set_title('Average Smash Factor by Club Type')
            ax2.set_ylabel('Smash Factor')
            ax2.set_ylim(0.9, 1.4)
            ax2.grid(True, alpha=0.3, axis='y')
            
            # Color bars based on quality
            for bar, val in zip(bars, smash_data):
                if val >= 1.25:
                    bar.set_color('green')
                elif val >= 1.2:
                    bar.set_color('yellow')
                else:
                    bar.set_color('red')
        
        # 3. Consistency Comparison
        ax3 = axes[1, 0]
        cv_data = []
        
        for club in club_names:
            data = valid_clubs[club]
            if 'Carry Distance' in data.columns:
                cv = data['Carry Distance'].std() / data['Carry Distance'].mean() * 100
                cv_data.append(cv)
        
        if cv_data:
            bars = ax3.bar(club_names, cv_data)
            ax3.set_xticklabels(club_names, rotation=45, ha='right')
            ax3.set_title('Distance Consistency by Club Type')
            ax3.set_ylabel('Coefficient of Variation (%)')
            ax3.set_ylim(0, 30)
            ax3.grid(True, alpha=0.3, axis='y')
            
            # Color bars based on consistency
            for bar, val in zip(bars, cv_data):
                if val < 10:
                    bar.set_color('green')
                elif val < 15:
                    bar.set_color('yellow')
                else:
                    bar.set_color('red')
        
        # 4. Directional Bias Comparison
        ax4 = axes[1, 1]
        direction_data = []
        
        for club in club_names:
            data = valid_clubs[club]
            if 'Launch Direction' in data.columns:
                direction_data.append(data['Launch Direction'].mean())
        
        if direction_data:
            bars = ax4.bar(club_names, direction_data)
            ax4.set_xticklabels(club_names, rotation=45, ha='right')
            ax4.set_title('Directional Bias by Club Type')
            ax4.set_ylabel('Average Launch Direction (°)')
            ax4.axhline(0, color='black', linestyle='-', alpha=0.3)
            ax4.grid(True, alpha=0.3, axis='y')
            
            # Color bars based on bias
            for bar, val in zip(bars, direction_data):
                if abs(val) < 3:
                    bar.set_color('green')
                elif abs(val) < 5:
                    bar.set_color('yellow')
                else:
                    bar.set_color('red')
        
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        plt.show()
    
    def analyze_club_gapping(self):
        """Analyze club gapping across the set."""
        print("\n" + "=" * 70)
        print("CLUB GAPPING ANALYSIS")
        print("=" * 70)
        
        if not self.club_data:
            print("No club data available")
            return
        
        # Define club order for proper gapping analysis
        club_order = [
            'Driver', '3-wood', '5-wood', '7-wood', 'Hybrid', '3-hybrid', '4-hybrid',
            '4-iron', '5-iron', '6-iron', '7-iron', '8-iron', '9-iron', 'Pw', 'Gw', 'Sw', 'Lw'
        ]
        
        # Filter to clubs with enough data
        valid_clubs = {club: data for club, data in self.club_data.items() 
                      if len(data) >= 5 and club in club_order}
        
        if len(valid_clubs) < 3:
            print("Need at least 3 different clubs for gapping analysis")
            return
        
        # Get average distances for each club
        club_distances = {}
        for club in club_order:
            if club in valid_clubs and 'Carry Distance' in valid_clubs[club].columns:
                club_distances[club] = valid_clubs[club]['Carry Distance'].mean()
        
        # Create gapping table
        gap_data = []
        prev_club = None
        prev_distance = None
        
        for club in club_order:
            if club in club_distances:
                distance = club_distances[club]
                gap = prev_distance - distance if prev_distance else None
                
                gap_data.append({
                    'Club': club,
                    'Avg Distance': distance,
                    'Gap': gap if gap else None
                })
                
                prev_club = club
                prev_distance = distance
        
        # Display gapping table
        gap_df = pd.DataFrame(gap_data)
        print("\n📏 CLUB GAPPING ANALYSIS")
        print(gap_df.to_string(index=False))
        
        # Check for gapping issues
        print("\n🔍 GAPPING ISSUES:")
        issues_found = False
        
        for i in range(1, len(gap_data)):
            current = gap_data[i]
            if current['Gap'] is not None:
                if current['Gap'] < 5:
                    print(f"⚠️ Too small gap: {gap_data[i-1]['Club']} to {current['Club']} = {current['Gap']:.1f} yards")
                    issues_found = True
                elif current['Gap'] > 25:
                    print(f"⚠️ Potential distance gap: {gap_data[i-1]['Club']} to {current['Club']} = {current['Gap']:.1f} yards")
                    issues_found = True
        
        if not issues_found:
            print("✓ No significant gapping issues detected")
        
        # Create gapping chart
        self._create_gapping_chart(gap_data)
    
    def _create_gapping_chart(self, gap_data):
        """Create visual chart for club gapping."""
        if not gap_data:
            return
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        clubs = [d['Club'] for d in gap_data]
        distances = [d['Avg Distance'] for d in gap_data]
        gaps = [d['Gap'] if d['Gap'] else 0 for d in gap_data]
        
        # Create bar chart for distances
        bars = ax.bar(clubs, distances, width=0.6)
        
        # Add distance labels on top of bars
        for bar, distance in zip(bars, distances):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                   f'{distance:.0f}', ha='center', va='bottom', fontsize=10)
        
        # Add gap labels between bars
        for i in range(1, len(clubs)):
            if gaps[i] > 0:
                x_pos = i - 0.5
                y_pos = min(distances[i-1], distances[i]) + (abs(distances[i-1] - distances[i]) / 2)
                ax.text(x_pos, y_pos, f'{gaps[i]:.0f}', ha='center', va='center',
                       bbox=dict(boxstyle='round', facecolor='white', alpha=0.7),
                       fontsize=9, color='red' if gaps[i] < 8 or gaps[i] > 25 else 'black')
        
        ax.set_title('Club Distance Gapping Analysis', fontsize=14, fontweight='bold')
        ax.set_xlabel('Club')
        ax.set_ylabel('Carry Distance (yards)')
        ax.grid(True, axis='y', alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
    
    def get_club_improvement_areas(self):
        """Identify improvement areas for each club."""
        print("\n" + "=" * 70)
        print("CLUB-SPECIFIC IMPROVEMENT AREAS")
        print("=" * 70)
        
        if not self.club_data:
            print("No club data available")
            return
        
        for club, data in self.club_data.items():
            if len(data) < 5:  # Skip clubs with too few swings
                continue
                
            print(f"\n📌 {club.upper()} - {len(data)} swings")
            print("-" * 40)
            
            issues = []
            
            # 1. Check consistency
            if 'Carry Distance' in data.columns:
                cv = data['Carry Distance'].std() / data['Carry Distance'].mean() * 100
                if cv > 15:
                    issues.append(f"High distance variability (CV={cv:.1f}%)")
            
            # 2. Check strike quality
            if 'Smash Factor' in data.columns:
                avg_smash = data['Smash Factor'].mean()
                if avg_smash < 1.2:
                    issues.append(f"Poor strike quality (Smash={avg_smash:.2f})")
            
            # 3. Check directional bias
            if 'Launch Direction' in data.columns:
                avg_direction = data['Launch Direction'].mean()
                if abs(avg_direction) > 5:
                    bias = "right" if avg_direction > 0 else "left"
                    issues.append(f"Consistent {bias} bias ({avg_direction:.1f}°)")
            
            # 4. Check attack angle
            if 'Attack Angle' in data.columns:
                avg_attack = data['Attack Angle'].mean()
                if club == 'Driver' and avg_attack < -2:
                    issues.append(f"Too steep with driver ({avg_attack:.1f}°)")
                elif club not in ['Driver', '3-wood', '5-wood'] and avg_attack > 0:
                    issues.append(f"Too shallow with {club} ({avg_attack:.1f}°)")
            
            # Display issues
            if issues:
                for issue in issues:
                    print(f"⚠️ {issue}")
            else:
                print("✓ No major issues detected")
            
            # Add recommendation
            if issues:
                print("\nRecommendation:")
                if 'Poor strike quality' in str(issues):
                    print("  → Practice with impact tape to improve center contact")
                elif 'High distance variability' in str(issues):
                    print("  → Focus on consistent tempo and setup with this club")
                elif 'bias' in str(issues):
                    print("  → Check alignment and grip when using this club")
                elif 'Too steep' in str(issues):
                    print("  → Work on shallowing your attack angle")
                elif 'Too shallow' in str(issues):
                    print("  → Practice hitting down more with this club")
    
    def create_club_dashboard(self, club_type=None):
        """Create a dashboard for a specific club or all clubs."""
        if club_type and club_type not in self.club_data:
            print(f"No data available for club type: {club_type}")
            return
        
        if club_type:
            # Create dashboard for specific club
            self._create_single_club_dashboard(club_type)
        else:
            # Create overview dashboard for all clubs
            self._create_all_clubs_dashboard()
    
    def _create_single_club_dashboard(self, club_type):
        """Create detailed dashboard for a specific club."""
        club_data = self.club_data[club_type]
        
        if len(club_data) < 5:
            print(f"Not enough data for {club_type} dashboard (need at least 5 swings)")
            return
        
        fig = plt.figure(figsize=(16, 10))
        fig.suptitle(f'{club_type} Analysis Dashboard', fontsize=16, fontweight='bold')
        
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Distance Distribution
        ax1 = fig.add_subplot(gs[0, 0])
        if 'Carry Distance' in club_data.columns:
            ax1.hist(club_data['Carry Distance'], bins=15, edgecolor='black')
            ax1.axvline(club_data['Carry Distance'].mean(), color='red', linestyle='--',
                       label=f'Avg: {club_data["Carry Distance"].mean():.1f}')
            ax1.set_title('Distance Distribution')
            ax1.set_xlabel('Carry Distance (yards)')
            ax1.legend()
        
        # 2. Launch Conditions
        ax2 = fig.add_subplot(gs[0, 1])
        if 'Launch Angle' in club_data.columns and 'Ball Speed' in club_data.columns:
            scatter = ax2.scatter(club_data['Launch Angle'], club_data['Ball Speed'],
                                c=club_data['Carry Distance'], cmap='viridis')
            ax2.set_title('Launch Conditions')
            ax2.set_xlabel('Launch Angle (degrees)')
            ax2.set_ylabel('Ball Speed (mph)')
            plt.colorbar(scatter, ax=ax2, label='Distance (yards)')
        
        # 3. Directional Dispersion
        ax3 = fig.add_subplot(gs[0, 2])
        if 'Launch Direction' in club_data.columns and 'Side Carry' in club_data.columns:
            ax3.scatter(club_data['Launch Direction'], club_data['Side Carry'], alpha=0.7)
            ax3.axhline(0, color='gray', linestyle='-', alpha=0.3)
            ax3.axvline(0, color='gray', linestyle='-', alpha=0.3)
            ax3.set_title('Directional Dispersion')
            ax3.set_xlabel('Launch Direction (degrees)')
            ax3.set_ylabel('Side Carry (yards)')
            
            # Add target zone
            circle = plt.Circle((0, 0), 15, fill=False, color='green', linestyle='--')
            ax3.add_patch(circle)
        
        # 4. Strike Quality
        ax4 = fig.add_subplot(gs[1, 0])
        if 'Smash Factor' in club_data.columns:
            ax4.hist(club_data['Smash Factor'], bins=15, edgecolor='black')
            ax4.axvline(club_data['Smash Factor'].mean(), color='red', linestyle='--',
                       label=f'Avg: {club_data["Smash Factor"].mean():.2f}')
            ax4.axvline(1.25, color='green', linestyle='--', label='Target: 1.25')
            ax4.set_title('Strike Quality (Smash Factor)')
            ax4.set_xlabel('Smash Factor')
            ax4.legend()
        
        # 5. Swing Path Analysis
        ax5 = fig.add_subplot(gs[1, 1])
        if 'Club Path' in club_data.columns and 'Attack Angle' in club_data.columns:
            ax5.scatter(club_data['Club Path'], club_data['Attack Angle'], alpha=0.7)
            ax5.axhline(0, color='gray', linestyle='-', alpha=0.3)
            ax5.axvline(0, color='gray', linestyle='-', alpha=0.3)
            ax5.set_title('Swing Path Analysis')
            ax5.set_xlabel('Club Path (degrees)')
            ax5.set_ylabel('Attack Angle (degrees)')
            
            # Add target zone
            if club_type == 'Driver':
                rect = plt.Rectangle((-2, -1), 4, 4, fill=False, color='green', linestyle='--')
            else:
                rect = plt.Rectangle((-2, -4), 4, 4, fill=False, color='green', linestyle='--')
            ax5.add_patch(rect)
        
        # 6. Spin Analysis
        ax6 = fig.add_subplot(gs[1, 2])
        if 'Spin Rate' in club_data.columns and 'Spin Axis' in club_data.columns:
            ax6.scatter(club_data['Spin Axis'], club_data['Spin Rate'], alpha=0.7)
            ax6.axvline(0, color='gray', linestyle='-', alpha=0.3)
            ax6.set_title('Spin Characteristics')
            ax6.set_xlabel('Spin Axis (degrees)')
            ax6.set_ylabel('Spin Rate (rpm)')
            
            # Add target zone for spin axis
            ax6.axvspan(-10, 10, alpha=0.2, color='green')
        
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        plt.show()
    
    def _create_all_clubs_dashboard(self):
        """Create overview dashboard for all clubs."""
        valid_clubs = {club: data for club, data in self.club_data.items() if len(data) >= 5}
        
        if not valid_clubs:
            print("Not enough data for club dashboard")
            return
        
        fig = plt.figure(figsize=(16, 12))
        fig.suptitle('Club Performance Overview', fontsize=16, fontweight='bold')
        
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # 1. Distance Comparison
        ax1 = fig.add_subplot(gs[0, 0])
        club_names = list(valid_clubs.keys())
        avg_distances = [data['Carry Distance'].mean() if 'Carry Distance' in data.columns else 0 
                        for data in valid_clubs.values()]
        std_distances = [data['Carry Distance'].std() if 'Carry Distance' in data.columns else 0 
                        for data in valid_clubs.values()]
        
        # Sort by average distance
        sorted_indices = np.argsort(avg_distances)[::-1]
        club_names = [club_names[i] for i in sorted_indices]
        avg_distances = [avg_distances[i] for i in sorted_indices]
        std_distances = [std_distances[i] for i in sorted_indices]
        
        bars = ax1.bar(club_names, avg_distances, yerr=std_distances, capsize=5)
        ax1.set_title('Average Carry Distance by Club')
        ax1.set_ylabel('Carry Distance (yards)')
        ax1.grid(True, axis='y', alpha=0.3)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 2. Gapping Analysis
        ax2 = fig.add_subplot(gs[0, 1])
        # Reuse data from above, already sorted by distance
        for i in range(len(club_names) - 1):
            gap = avg_distances[i] - avg_distances[i+1]
            x_pos = i + 0.5
            y_pos = avg_distances[i+1] + (gap / 2)
            ax2.text(x_pos, y_pos, f'{gap:.0f}', ha='center', va='center',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.7),
                    fontsize=9, color='red' if gap < 8 or gap > 25 else 'black')
        
        ax2.bar(club_names, avg_distances)
        ax2.set_title('Club Gapping Analysis')
        ax2.set_ylabel('Carry Distance (yards)')
        ax2.grid(True, axis='y', alpha=0.3)
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 3. Consistency Comparison
        ax3 = fig.add_subplot(gs[1, 0])
        cv_values = []
        for club, data in valid_clubs.items():
            if 'Carry Distance' in data.columns:
                cv = data['Carry Distance'].std() / data['Carry Distance'].mean() * 100
                cv_values.append(cv)
            else:
                cv_values.append(0)
        
        # Use same order as distance chart
        cv_values = [cv_values[i] for i in sorted_indices]
        
        bars = ax3.bar(club_names, cv_values)
        ax3.set_title('Distance Consistency by Club')
        ax3.set_ylabel('Coefficient of Variation (%)')
        ax3.set_ylim(0, 30)
        ax3.grid(True, axis='y', alpha=0.3)
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Color bars based on consistency
        for bar, val in zip(bars, cv_values):
            if val < 10:
                bar.set_color('green')
            elif val < 15:
                bar.set_color('yellow')
            else:
                bar.set_color('red')
        
        # 4. Strike Quality Comparison
        ax4 = fig.add_subplot(gs[1, 1])
        smash_values = []
        for club, data in valid_clubs.items():
            if 'Smash Factor' in data.columns:
                smash = data['Smash Factor'].mean()
                smash_values.append(smash)
            else:
                smash_values.append(0)
        
        # Use same order as distance chart
        smash_values = [smash_values[i] for i in sorted_indices]
        
        bars = ax4.bar(club_names, smash_values)
        ax4.set_title('Strike Quality by Club')
        ax4.set_ylabel('Smash Factor')
        ax4.set_ylim(0.9, 1.4)
        ax4.axhline(1.25, color='green', linestyle='--', label='Target')
        ax4.grid(True, axis='y', alpha=0.3)
        ax4.legend()
        plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Color bars based on strike quality
        for bar, val in zip(bars, smash_values):
            if val >= 1.25:
                bar.set_color('green')
            elif val >= 1.2:
                bar.set_color('yellow')
            else:
                bar.set_color('red')
        
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        plt.show()


# Example usage:
import os

# Create the aggregator - it will automatically load all CSV files from 'data' folder
aggregator = GolfDataAggregator('data')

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

# Analyze specific club (example: Driver)
# aggregator.get_club_statistics('Driver')
# aggregator.create_club_dashboard('Driver')

# Get club-specific improvement areas
aggregator.get_club_improvement_areas()