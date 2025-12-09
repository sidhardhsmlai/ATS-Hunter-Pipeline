import time
from urllib.parse import urljoin
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException, TimeoutException
from src.logger import logger

class CareerNavigator:
    def __init__(self, driver):
        self.driver = driver

    def safe_get(self, url):
        try:
            self.driver.get(url)
            return True
        except (WebDriverException, TimeoutException):
            if "https" in url:
                fallback = url.replace("https", "http")
                try:
                    self.driver.get(fallback)
                    return True
                except:
                    return False
        return False

    def find_careers_page(self, base_url):
        logger.info(f"   -> Hunting Careers Page: {base_url}")
        
        # 1. Heuristic Scanner
        endpoints = ['/careers', '/jobs', '/about-us/careers', '/join-us', '/work-with-us']
        for path in endpoints:
            test_url = urljoin(base_url, path)
            try:
                self.driver.get(test_url)
                
                # [FIX] Soft 404 Detection
                # Checks if the page says "Not Found" even if the URL is valid
                page_title = self.driver.title.lower()
                bad_signals = ["404", "not found", "error", "doesn't exist", "whoops", "back to home"]
                
                if not any(s in page_title for s in bad_signals) and len(self.driver.page_source) > 500:
                    logger.info(f"      [Heuristic Hit] Found probable careers page: {path}")
                    return test_url
            except: 
                continue

        # 2. Main Page Scan
        if not self.safe_get(base_url): 
            logger.warning(f"      [Dead Link] Could not load homepage: {base_url}")
            return None # Return None explicitly so main.py knows to skip
        
        try:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
        except: pass

        # Keyword Scan
        keywords = ["careers", "join us", "work with us", "hiring", "openings", "jobs", "join the team"]
        
        try:
            elements = self.driver.find_elements(By.TAG_NAME, "a") + self.driver.find_elements(By.TAG_NAME, "button")
            
            for elem in elements:
                try:
                    if not elem.is_displayed(): continue
                    txt = elem.text.lower().strip()
                    
                    if any(k in txt for k in keywords) and len(txt) < 30:
                        if elem.tag_name == 'button':
                            self.driver.execute_script("arguments[0].click();", elem)
                            time.sleep(2)
                            return self.driver.current_url
                        
                        link = elem.get_attribute('href')
                        if link:
                            logger.info(f"      [DOM Hit] Found link via keyword: '{txt}'")
                            return link
                except: continue
        except Exception as e:
            pass
        
        logger.info("      [Fallback] No specific careers link found. Using Homepage.")
        return base_url