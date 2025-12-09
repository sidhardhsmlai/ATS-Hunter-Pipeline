# src/ats_engine.py
import time
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException, TimeoutException
from src.logger import logger
from src.stats import tracker

class ATSEngine:
    def __init__(self, driver):
        self.driver = driver
        
        # Rule 3: Tech Stack Depth - The Signature Database
        # Maps ATS providers to their domains and unique CSS selectors (for Phase 4)
        self.signatures = {
            'zohorecruit': {
                'domains': ['zohorecruit.com', 'zohopublic.in', 'zohopublic.com'],
                'job_selectors': ['.rec-job-title', '.cw-job-title', '.lyte-job-title', 'h2.job-title'],
                'location_selectors': ['.rec-job-location', '.cw-job-location']
            },
            'lever': {
                'domains': ['lever.co'],
                'job_selectors': ['.posting-title', '.posting', 'a.posting-btn-submit'], # Added a common button selector
                'location_selectors': ['.sort-by-location', '.location', '.posting-category.committed']
            },
            'greenhouse': {
                'domains': ['greenhouse.io', 'boards.greenhouse.io'],
                'job_selectors': ['div.opening', 'td.cell', 'div[data-qa="job-list-container"]'], # Added a wrapper
                'location_selectors': ['.location']
            },
            'workable': {
                'domains': ['workable.com'],
                'job_selectors': ['li.job', 'h3.job-title', '.jobs-list-items li'],
                'location_selectors': ['.job-location']
            },
            'ashby': {
                'domains': ['ashbyhq.com'],
                'job_selectors': ['a[href*="ashbyhq.com/"]', 'div.ashby-job-posting'],
                'location_selectors': []
            }
        }

    def identify_ats(self, target_url):
        """
        Phase 3: ATS Intelligence Logic.
        1. Accesses target page and waits for redirects.
        2. Checks URL for Redirect Analysis (3.2).
        3. Checks DOM for Iframes (3.1).
        """
        ats_type = "generic"
        is_iframe = False

        try:
            # 1. Access page and wait for JS redirects
            self.driver.get(target_url)
            time.sleep(3) 
            
            # 2. Redirect Analysis (3.2)
            current_url = self.driver.current_url
            for ats, config in self.signatures.items():
                if any(d in current_url for d in config['domains']):
                    # Check if the URL changed from the initial target
                    if not current_url.startswith(target_url):
                         tracker.redirects_followed += 1
                         logger.info(f"      [ATS Detected] Redirected to {ats}")
                    else:
                         logger.info(f"      [ATS Detected] Domain match on landing page: {ats}")

                    tracker.increment_ats(ats)
                    return ats, False # False = Not an iframe
            
            # 3. Iframe Trap Handler (3.1)
            # Only check for iframes if a direct redirect wasn't detected
            iframes = self.driver.find_elements(By.TAG_NAME, 'iframe')
            for frame in iframes:
                src = frame.get_attribute('src')
                if src:
                    for ats, config in self.signatures.items():
                        if any(d in src for d in config['domains']):
                            logger.info(f"      [Iframe Breach] Found {ats} embedded in page!")
                            tracker.iframes_breached += 1
                            tracker.increment_ats(ats)
                            
                            # Switch Context to the Iframe (CRITICAL STEP)
                            self.driver.switch_to.frame(frame)
                            return ats, True # True = Is an iframe
                            
        except Exception as e:
            logger.warning(f"      [ATS Error] {type(e).__name__}: {str(e)[:50]}")
            
        # If no ATS found via URL or Iframe
        return "generic", False
    