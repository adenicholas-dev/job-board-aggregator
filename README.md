# Job Board Aggregator & Scraper

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-43B02A?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)

## 📋 Overview

An intelligent job aggregation system that scrapes remote job listings from multiple platforms, identifies keyword matches, tracks job lifecycle (new/active/closed), and generates visual HTML reports. Built for job seekers who want to automate their job search and focus only on relevant opportunities.

The scraper monitors WeWorkRemotely, RemoteOK, and Airbnb's job boards, eliminates duplicates using smart fingerprinting, and alerts you to positions matching your skills.

## ✨ Features

- 🌐 **Multi-Platform Scraping**
  - WeWorkRemotely (trending remote jobs)
  - RemoteOK (remote job API)
  - Airbnb Careers (Greenhouse API)
  - Easily extensible to add more sources

- 🎯 **Keyword Matching**
  - Customizable keyword list (python, data, API, etc.)
  - Automatic filtering of relevant positions
  - Match tracking with highlighted keywords

- 🔍 **Smart Duplicate Detection**
  - Unique fingerprinting algorithm
  - Normalizes job titles and company names
  - Removes common variations (Senior/Junior/Lead)

- 📊 **Job Lifecycle Tracking**
  - Monitors when jobs appear and disappear
  - Tracks active vs closed positions
  - Historical data retention in SQLite database

- 📈 **Visual HTML Reports**
  - Auto-generated, beautifully formatted reports
  - Summary statistics (new, matched, closed jobs)
  - Automatically opens in browser
  - Timestamped report files for history

- 💾 **CSV Export**
  - Export active jobs to CSV
  - Export matching jobs separately
  - Easy integration with spreadsheets

## 🛠️ Technologies Used

- **Python 3.8+** - Core programming language
- **BeautifulSoup4** - HTML parsing for web scraping
- **Requests** - HTTP library for API calls and page fetching
- **SQLite3** - Local database for job storage and tracking
- **Pandas** - CSV export and data manipulation
- **python-dotenv** - Environment variable management
- **Regex** - Text processing and fingerprinting

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. **Clone this repository:**
```bash
   git clone https://github.com/adenicholas-dev/job-board-aggregator.git
```

2. **Navigate to project directory:**
```bash
   cd job-board-aggregator
```

3. **Install required packages:**
```bash
   pip install -r requirements.txt
```

4. **Configure environment (optional for email notifications):**
   - Create a `.env` file in the project directory
   - Add your email settings (currently not implemented in code):
```
     SENDER_EMAIL=your-email@gmail.com
     SENDER_PASSWORD=your-app-password
     RECEIVER_EMAIL=recipient@email.com
```

## 🚀 Usage

### Basic Usage

Simply run the script:
```bash
python main.py
```

The script will automatically:
1. Scrape all configured job boards
2. Remove duplicates
3. Save jobs to database
4. Match against your keywords
5. Generate HTML report
6. Export to CSV files
7. Open the report in your browser

### Sample Output
```
============================================================
🔍 JOB SCRAPER STARTING
============================================================

[1] Scraping 3 job boards...
    ✅ Found 487 total jobs

[2] Removing duplicates...
    ✅ 324 unique jobs (163 duplicates)

[3] Saving to database...
    ✅ 324 new jobs, 87 keyword matches

[4] Generating report...
    ✅ Report created with 87 matching jobs
    🌐 Opening in browser...

[5] Exporting to CSV...
    ✅ Saved to active_jobs.csv and matching_jobs.csv

============================================================
✅ JOB SCRAPER COMPLETE
============================================================
📊 New: 324 | Matches: 87 | Closed: 0
============================================================
```

### Customizing Keywords

Edit the `KEYWORDS` list in `main.py` (line 10):
```python
KEYWORDS = [
    "python",
    "data",
    "api",
    "engineer",
    "developer",
    "backend",
    "web scraping",
    # Add your own keywords
    "machine learning",
    "django",
    "fastapi"
]
```

### Running on Schedule

**Windows (Task Scheduler):**
```bash
# Create a batch file: run_scraper.bat
@echo off
cd C:\path\to\job-board-aggregator
python main.py
```

**Mac/Linux (cron):**
```bash
# Edit crontab
crontab -e

# Run daily at 9 AM
0 9 * * * cd /path/to/job-board-aggregator && python3 main.py
```

## 📊 Generated Files

### HTML Reports (in `reports/` folder)
```
reports/jobs_20260117_143052.html
```
- Visual dashboard with job statistics
- Color-coded sections
- Clickable job listings
- Keyword highlights

### CSV Exports

**active_jobs.csv:**
```csv
id,fingerprint,title,company,location,source,first_seen,last_seen,is_active
1,acme_inc_python_developer,Python Developer,Acme Inc,Remote,RemoteOK,2026-01-17,2026-01-17,1
```

**matching_jobs.csv:**
```csv
title,company,location,source,keyword
Python Developer,Acme Inc,Remote,RemoteOK,python
Backend Engineer,TechCorp,USA,WeWorkRemotely,backend
```

## 📁 Project Structure
```
job-board-aggregator/
│
├── main.py                    # Main scraper script
├── .env                       # Email config (optional - YOU create)
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── .gitignore                 # Git ignore rules
│
├── jobs.db                    # SQLite database (auto-generated)
├── active_jobs.csv            # Exported active jobs (auto-generated)
├── matching_jobs.csv          # Exported matches (auto-generated)
│
└── reports/                   # HTML reports folder (auto-created)
    └── jobs_20260117_143052.html
```

## 🔧 Dependencies

**requirements.txt:**
```
requests==2.31.0
beautifulsoup4==4.12.2
pandas==2.1.3
python-dotenv==1.0.0
lxml==4.9.3
```

Install all with:
```bash
pip install -r requirements.txt
```

## 📝 How It Works

### 1. Scraping Strategy
- **WeWorkRemotely**: Scrapes 5 pages of trending remote jobs via HTML parsing
- **RemoteOK**: Uses their public JSON API for real-time job data
- **Airbnb**: Fetches from Greenhouse ATS API

### 2. Duplicate Detection
Creates a unique fingerprint for each job:
```python
company_title_location → normalize → remove variations → hash
"Google Senior Python Engineer Remote" → "google_python_engineer_remote"
```

### 3. Database Schema

**jobs table:**
- Stores all unique jobs with lifecycle tracking
- `fingerprint` ensures uniqueness
- `first_seen` and `last_seen` track job age
- `is_active` flags current availability

**matches table:**
- Links jobs to matched keywords
- Allows historical keyword tracking
- Enables trend analysis

### 4. Report Generation
- Queries database for new matches
- Generates HTML with inline CSS
- Auto-opens in default browser
- Saves timestamped file for history

## 🎯 Supported Job Boards

Currently scraping:
- ✅ **WeWorkRemotely** - Top trending remote positions
- ✅ **RemoteOK** - Global remote job aggregator
- ✅ **Airbnb** - Direct company careers API

**Easy to add more boards** - just add a new scraping function and append to `all_jobs` list.

## ⚙️ Configuration

### Adjusting Scrape Depth

**WeWorkRemotely pages** (line 18):
```python
for i in range(0, 5):  # Change 5 to scrape more/fewer pages
```

### Database Behavior

**Fresh start each run** (lines 128-130):
```python
# Delete old database to start fresh
if os.path.exists('jobs.db'):
    os.remove('jobs.db')
```

**To keep historical data**, comment out these lines:
```python
# if os.path.exists('jobs.db'):
#     os.remove('jobs.db')
```

## 🚨 Best Practices

### Responsible Scraping
- **Respect rate limits**: Don't run too frequently (daily is recommended)
- **Follow robots.txt**: Check each site's scraping policies
- **Use APIs when available**: RemoteOK and Airbnb provide official APIs
- **Personal use only**: Don't redistribute scraped data commercially

### Data Privacy
- Job listings are public information
- Don't scrape personal contact information
- Respect GDPR and data protection laws

## 🐛 Troubleshooting

### "Connection Error" or Timeout
```python
# Add timeout and retry logic
response = requests.get(url, timeout=10)
```

### "No matching jobs found"
- Check if your keywords are too specific
- Verify job boards are accessible
- Check keyword spelling and case

### Database Locked Error
- Close any programs accessing `jobs.db`
- Delete `jobs.db` and run again

### CSV Export Fails
```bash
# Ensure pandas is installed
pip install pandas
```

### Report Doesn't Open
- Check if `reports/` folder exists
- Manually open HTML file from reports folder
- Verify browser is set as default application

## 🛣️ Roadmap

- [ ] Add more job boards (Indeed, LinkedIn, Glassdoor)
- [ ] Email notifications for new matches
- [ ] Telegram/Slack bot integration
- [ ] Machine learning for job relevance scoring
- [ ] Salary data extraction and analysis
- [ ] Application tracking integration
- [ ] Chrome extension for one-click apply
- [ ] Resume keyword matching

## 💡 Use Cases

- **Active Job Seekers**: Automate daily job search across platforms
- **Career Transitions**: Track emerging roles in new fields
- **Recruiters**: Monitor competitor job postings
- **Market Research**: Analyze hiring trends and salary ranges
- **Freelancers**: Find contract and remote opportunities

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/NewJobBoard`)
3. Add your job board scraper
4. Commit your changes (`git commit -m 'Add LinkedIn scraper'`)
5. Push to the branch (`git push origin feature/NewJobBoard`)
6. Open a Pull Request

**Ideas for contributions:**
- Add new job boards
- Improve duplicate detection algorithm
- Add email/notification system
- Create web dashboard
- Add job application tracking

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for **personal job search automation only**. Users are responsible for:
- Complying with each website's Terms of Service
- Respecting rate limits and robots.txt
- Not using data for commercial purposes
- Following employment and data privacy laws

The author is not responsible for any misuse of this software.

## 📧 Contact

**Adenikinju Nicholas**

- 📧 Email: adenikinjunicholas@gmail.com
- 💼 Portfolio: [View My Work](your-canva-portfolio-link)
- 🔗 LinkedIn: [Connect with me](www.linkedin.com/in/ade-nick)
- 💻 GitHub: [@adenicholas-dev](https://github.com/adenicholas-dev)

---

⭐ **If this tool helps your job search, please give it a star!**

*Built with ❤️ by Nicholas | Last Updated: January 2026*