import os

# --- PATHS ---
# Robust path handling ensures this works on both Windows and Mac/Linux
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# File Names
INPUT_FILE = os.path.join(DATA_DIR, 'raw_data.csv')
OUTPUT_FILE = os.path.join(DATA_DIR, 'GrowthForImpact_Submission.xlsx')

# --- SCRAPER SETTINGS ---
TIMEOUT_SECONDS = 15      # Strict timeout to prevent hanging on bad sites
MAX_RETRIES = 1           # Retry protocol for connection failures
BATCH_SAVE_SIZE = 10      # Save every 10 rows (Crash protection)
DRIVER_RESTART_EVERY = 50 # Restart browser every 50 sites (Memory protection)
MAX_JOBS_PER_COMPANY = 3  # Recruiter's strict limit

# --- BROWSER ---
# Anti-Bot User Agent to look like a real human on Chrome Windows
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"