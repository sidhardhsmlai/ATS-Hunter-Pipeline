import pandas as pd
from src.logger import logger
from src.config import INPUT_FILE

class DataCleaner:
    @staticmethod
    def load_data():
        """
        Phase 1.1: The Encoding Lottery (Windows Safety).
        Recruiters often save CSVs in Excel (cp1252), which crashes standard Python scripts.
        We try multiple encodings to ensure robustness.
        """
        encodings = ['utf-8', 'cp1252', 'latin1', 'utf-16']
        
        for encoding in encodings:
            try:
                logger.info(f"Attempting to read CSV with encoding: {encoding}")
                try:
                    df = pd.read_csv(INPUT_FILE, encoding=encoding)
                except FileNotFoundError:
                    logger.error(f"CRITICAL: Data file not found at {INPUT_FILE}")
                    return None
                
                # If successful:
                logger.info(f"Successfully loaded {len(df)} rows using {encoding}.")
                return df
            except UnicodeDecodeError:
                logger.warning(f"Failed with {encoding}, retrying...")
                continue
                
        logger.error("CRITICAL: Could not read the CSV file with any standard encoding.")
        return None

    @staticmethod
    def validate_row(startup_name, url):
        """
        Phase 1.2: Garbage Filter.
        Removes instructional 'Example' rows and empty/short URLs to prevent crashes.
        """
        if pd.isna(startup_name) or pd.isna(url):
            return False
        
        startup_str = str(startup_name).strip()
        url_str = str(url).strip()
        
        # Filter Recruiter's "Example" rows
        if "Example" in startup_str or "DoNotProcess" in startup_str:
            return False
            
        if len(url_str) < 4: # "http" is 4 chars
            return False
            
        return True

    @staticmethod
    def normalize_url(url):
        """
        Phase 1.3: Protocol Normalizer.
        Ensures every URL starts with http/https. Handles 'nanomatics.com' cases.
        """
        url = str(url).strip()
        if url.endswith('/'): 
            url = url[:-1]
            
        if not url.startswith('http'):
            return 'https://' + url
        return url

    @staticmethod
    def initialize_output_schema(startup, url):
        """
        Phase 1.3: Wide Format Enforcer.
        Pre-fills the dictionary with 'NA'. 
        Guarantees strict column alignment even if 0 jobs are found.
        """
        return {
            'Startup': startup,
            'Website URL': url,
            'Careers Page URL': "NA",
            'Job listings page URL': "NA",
            'job post1 title': "NA", 'job post1 URL': "NA",
            'job post2 title': "NA", 'job post2 URL': "NA",
            'job post3 title': "NA", 'job post3 URL': "NA"
        }