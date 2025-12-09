import logging
import os
import sys
from src.config import LOG_DIR

def setup_logger():
    """
    Sets up a dual-logging system:
    1. execution.log -> Saves all details (INFO level) for post-run analysis.
    2. Console -> Prints details to screen so you see real-time progress.
    """
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
        
    log_file = os.path.join(LOG_DIR, 'execution.log')
    
    # Create a custom logger
    logger = logging.getLogger("ATS_Hunter")
    logger.setLevel(logging.INFO)
    
    # Avoid duplicate logs if function is called twice
    if logger.handlers:
        return logger

    # File Handler (Saves the proof of work)
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console Handler (Visual feedback)
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter('%(message)s') # Simpler format for console
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger

logger = setup_logger()