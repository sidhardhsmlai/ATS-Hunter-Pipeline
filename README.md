# 🕷️ ATS Hunter: Automated Job Discovery Pipeline

## 🧩 Problem Statement
Startup job listings are often unstructured, hosted on diverse Applicant Tracking Systems (ATS), or hidden behind "Apply" buttons on custom domains. Aggregating this data requires more than simple HTML scraping—it requires a system that can "hunt" for the true data source.

**The Challenge:**
- Input: ~350 unstructured, "unclean" startup URLs (many dead or broken).
- Constraint: Extract high-fidelity job data without hallucinating links.
- Complexity: Jobs are often hidden inside **Iframes** (Zoho/Greenhouse) or behind JavaScript redirects.

## 🚀 Solution Architecture
I engineered **Operation GFI01**, a resilient Python pipeline that mimics human navigation logic to locate and extract job data.

### Key Technical Features (Rule 6: Innovation)
- **The "Two-Hop" Discovery Engine:** Uses heuristic scanning (checking endpoints like /careers, /jobs) before falling back to DOM traversal.
- **Iframe Trap Handler:** Automatically detects and switches context to embedded ATS forms (Zoho Recruit, Greenhouse) that are invisible to standard scrapers.
- **Smart Resilience:** Implemented a "Soft 404" detector and an Encoding Fallback strategy (UTF-8 -> CP1252) to handle non-standard source files.
- **Anti-Bot Evasion:** Uses "Eager Loading" and randomized user-agents to bypass basic scraping defenses.

## 🛠️ Tech Stack (Rule 3)
- **Core:** Python 3.9+
- **Browser Automation:** Selenium WebDriver (Headless Chrome)
- **Data Processing:** Pandas, OpenPyXL
- **Architecture:** Modular Object-Oriented Design (Clean Separation of Concerns)

## 📂 Project Structure (Rule 4)
\\\	ext
GFI_Project/
├── src/
│   ├── ats_engine.py    # Logic for identifying Zoho/Lever/Greenhouse
│   ├── navigator.py     # Heuristic scanner for career pages
│   ├── extractor.py     # "Hail Mary" strategy for text extraction
│   └── cleaner.py       # Input resilience & encoding handling
├── data/                # Input CSV and Output Excel
├── logs/                # Execution logs for debugging
└── main.py              # Orchestrator
\\\

## ⚙️ How to Run (Rule 13)
1. **Clone the repository:**
   \git clone <repo-url>\
   
2. **Install Dependencies:**
   \pip install -r requirements.txt\

3. **Prepare Data:**
   Place your raw company list in \data/raw_data.csv\.

4. **Execute:**
   \python main.py\

## 🧠 Lessons Learned (Rule 7)
- **Data Integrity > Volume:** Early runs yielded 0 jobs because of "Soft 404" pages returning success codes. I implemented a DOM title scanner to fix this.
- **The "Windows" Trap:** The source data was encoded in CP1252 (Excel default), causing immediate crashes on Linux/Python default environments. I built an encoding lottery system to auto-detect the correct format.

## 📊 Sample Output
The pipeline generates an Excel file with two tabs:
1. **Data:** Wide-format job listings.
2. **Methodology:** An auto-generated report of the run's performance stats.
