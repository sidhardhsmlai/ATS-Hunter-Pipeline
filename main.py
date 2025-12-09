# main.py - OPERATION GFI01: TURBO MODE (OPTIMIZED)
import pandas as pd
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import InvalidSessionIdException
from webdriver_manager.chrome import ChromeDriverManager

# Modular Imports
from src.logger import logger
from src.cleaner import DataCleaner
from src.navigator import CareerNavigator
from src.ats_engine import ATSEngine
from src.extractor import JobExtractor
from src.stats import tracker
from src.config import (
    TIMEOUT_SECONDS, 
    USER_AGENT, 
    OUTPUT_FILE, 
    BATCH_SAVE_SIZE, 
    DRIVER_RESTART_EVERY,
    MAX_JOBS_PER_COMPANY
)

def setup_driver():
    """
    Init Chrome Driver with HIGH PERFORMANCE Settings.
    - Headless: Runs invisible (faster).
    - No Images: Saves bandwidth.
    - Eager: Doesn't wait for ads/tracking scripts to load.
    """
    options = Options()
    
    # 1. Headless Mode (Invisible = Faster)
    # We use the 'new' headless mode which is more stable
    options.add_argument('--headless=new') 
    options.add_argument("--window-size=1920,1080") # Keep big size for layout

    # 2. Disable Images & CSS (Bandwidth Saver)
    # This tells Chrome: "Don't download images, just give me text"
    prefs = {
        "profile.managed_default_content_settings.images": 2, 
        "profile.default_content_setting_values.notifications": 2,
        "profile.managed_default_content_settings.stylesheets": 2, # Optional: disable CSS
        "profile.managed_default_content_settings.cookies": 2,
        "profile.managed_default_content_settings.javascript": 1, # Keep JS ON!
        "profile.managed_default_content_settings.plugins": 1,
        "profile.managed_default_content_settings.popups": 2,
        "profile.managed_default_content_settings.geolocation": 2,
        "profile.managed_default_content_settings.media_stream": 2,
    }
    options.add_experimental_option("prefs", prefs)

    # 3. Eager Loading (Time Saver)
    # Selenium won't wait for the spinny circle to stop. 
    # It starts working as soon as the HTML is ready.
    options.page_load_strategy = 'eager'

    # Standard Anti-Bot stuff
    options.add_argument('--no-sandbox')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(f"user-agent={USER_AGENT}")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # Keep timeout strict so we don't hang on dead sites
    driver.set_page_load_timeout(TIMEOUT_SECONDS)
    
    return driver

def save_to_excel(results):
    try:
        if not results: return
        df_data = pd.DataFrame(results)
        method_text = tracker.get_report_text()
        df_method = pd.DataFrame([row.strip() for row in method_text.split('\n')], columns=["Methodology Report"])
        
        with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
            df_data.to_excel(writer, sheet_name='Data', index=False)
            df_method.to_excel(writer, sheet_name='Methodology', index=False)
            
        logger.info("      [Saved] Batch data written to Excel.")
    except Exception as e:
        logger.error(f"      [Save Error] {e}")

def main():
    logger.info("--- OPERATION GFI01: TURBO MODE START ---")
    
    df_input = DataCleaner.load_data()
    if df_input is None: return

    # Resume Logic
    results = []
    processed_urls = []
    
    if os.path.exists(OUTPUT_FILE):
        try:
            logger.info("--- Loading existing results to prevent data loss... ---")
            df_existing = pd.read_excel(OUTPUT_FILE, sheet_name='Data')
            results = df_existing.to_dict('records') 
            processed_urls = [str(x) for x in df_existing['Website URL'].tolist()]
            logger.info(f"--- RESUMING: Loaded {len(results)} records. ---")
        except Exception as e: 
            logger.warning(f"Could not load existing data: {e}")

    driver = setup_driver()
    navigator = CareerNavigator(driver)
    ats_engine = ATSEngine(driver)
    extractor = JobExtractor(driver)
    
    total_rows = len(df_input)
    
    try:
        for index, row in df_input.iterrows():
            startup = row.get('Startup', 'Unknown')
            raw_url = row.get('Website URL', '')
            
            if not DataCleaner.validate_row(startup, raw_url): continue
            clean_url = DataCleaner.normalize_url(raw_url)

            # Skip processed
            if str(clean_url) in processed_urls:
                continue

            try:
                # Memory Protocol
                if index > 0 and index % DRIVER_RESTART_EVERY == 0:
                    logger.info("--- MEMORY PROTOCOL: Restarting Driver ---")
                    driver.quit()
                    driver = setup_driver()
                    navigator = CareerNavigator(driver)
                    ats_engine = ATSEngine(driver)
                    extractor = JobExtractor(driver)
                
                logger.info(f"[{index+1}/{total_rows}] {startup}")
                tracker.increment_processed()
                
                # Phase 2: Navigation
                target_page = navigator.find_careers_page(clean_url)
                
                # Null Pointer Guard
                if not target_page:
                    logger.warning("      [Skip] Could not locate any valid page.")
                    continue

                # Phase 3: ATS Detection
                ats_type, is_iframe = ats_engine.identify_ats(target_page)
                
                if ats_type != 'generic':
                    logger.info(f"      -> ATS Lock: {ats_type.upper()}")
                
                # Phase 4: Extraction
                jobs = extractor.scrape_jobs(ats_type, ats_engine.signatures)
                
                logger.info(f"      -> Jobs Found: {len(jobs)}")
                
                if is_iframe:
                    driver.switch_to.default_content()

                # Format Output
                entry = DataCleaner.initialize_output_schema(startup, clean_url)
                entry['Careers Page URL'] = target_page
                entry['Job listings page URL'] = driver.current_url
                
                for i in range(MAX_JOBS_PER_COMPANY):
                    if i < len(jobs):
                        entry[f'job post{i+1} title'] = jobs[i]['title']
                        entry[f'job post{i+1} URL'] = jobs[i]['url']
                
                results.append(entry)

                if len(results) % BATCH_SAVE_SIZE == 0:
                    save_to_excel(results)

            except InvalidSessionIdException:
                logger.error("      [CRASH RECOVERY] Session died. Restarting Driver...")
                try: driver.quit()
                except: pass
                driver = setup_driver()
                navigator = CareerNavigator(driver)
                ats_engine = ATSEngine(driver)
                extractor = JobExtractor(driver)
                continue
            except Exception as e:
                logger.error(f"      [Row Error] {str(e)[:50]}")
                continue
                
    except KeyboardInterrupt:
        logger.info("USER ABORTED EXECUTION.")
    finally:
        save_to_excel(results)
        if driver: driver.quit()
        logger.info(tracker.get_report_text())
        logger.info("--- OPERATION GFI01: COMPLETE ---")

if __name__ == "__main__":
    main()