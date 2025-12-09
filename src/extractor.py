from selenium.webdriver.common.by import By
from src.logger import logger
from src.stats import tracker
from src.config import MAX_JOBS_PER_COMPANY

class JobExtractor:
    def __init__(self, driver):
        self.driver = driver

    def scrape_jobs(self, ats_type, ats_config_lookup):
        jobs = []
        
        if ats_type in ats_config_lookup:
            config = ats_config_lookup[ats_type]
            job_selectors = config['job_selectors']
            loc_selectors = config['location_selectors']
            is_generic = False
        else:
            is_generic = True
        
        try:
            job_elements = []
            
            if not is_generic:
                for selector in job_selectors:
                    found = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if found:
                        job_elements = found
                        break
            else:
                # [FIX] Strategy A: Link Text Match
                xpath = "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'apply') or contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'view role') or contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'opening') or contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'career')]"
                link_matches = self.driver.find_elements(By.XPATH, xpath)
                
                # [FIX] Strategy B: The "Hail Mary" (Text Match)
                # We execute this if we have fewer than 3 links, to ensure we didn't miss text-only jobs
                text_matches = []
                if len(link_matches) < 3:
                    css_broad = "[class*='job'], [class*='career'], [class*='title'], h3, h4"
                    potential = self.driver.find_elements(By.CSS_SELECTOR, css_broad)
                    # Filter for decent length to avoid "Menu" or huge paragraphs
                    text_matches = [el for el in potential if 10 < len(el.text) < 60][:5]
                
                # Combine results (Links have priority)
                job_elements = link_matches + text_matches

            # Extract Data
            for el in job_elements[:MAX_JOBS_PER_COMPANY]:
                try:
                    title = ""
                    link = ""
                    location = ""

                    if el.tag_name == 'a':
                        title = el.text.strip()
                        link = el.get_attribute('href')
                    else:
                        try:
                            # Try finding a link inside
                            link_elem = el.find_element(By.TAG_NAME, 'a')
                            title = link_elem.text.strip() or el.text.strip()
                            link = link_elem.get_attribute('href')
                        except: 
                            # If no link, it's just text. We still want it!
                            title = el.text.strip()
                            link = self.driver.current_url # Use current page as the link

                    # Location Hack
                    if not is_generic and loc_selectors:
                        for loc_sel in loc_selectors:
                            try:
                                parent = el.find_element(By.XPATH, "./..")
                                loc_elem = parent.find_element(By.CSS_SELECTOR, loc_sel)
                                location = loc_elem.text.strip()
                                if location:
                                    title = f"{title} ({location})"
                                    break
                            except: pass
                    
                    if link:
                        if ats_type in ['lever', 'greenhouse']:
                            link = link.split('?')[0]
                        
                    # Basic sanity check (Title length > 3 and unique)
                    if len(title) > 3 and "http" in link:
                        # Prevent duplicates in the same company list
                        if not any(j['title'] == title for j in jobs):
                            jobs.append({'title': title, 'url': link})
                            
                except Exception:
                    continue

        except Exception as e:
            logger.warning(f"      [Extraction Error] {str(e)[:50]}")

        if hasattr(tracker, 'add_jobs'):
            tracker.add_jobs(len(jobs))
            
        return jobs