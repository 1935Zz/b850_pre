import pandas as pd
from pathlib import Path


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
