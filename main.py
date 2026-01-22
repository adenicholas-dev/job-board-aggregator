import webbrowser
import requests
from bs4 import BeautifulSoup
import re
import sqlite3
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
load_dotenv()

KEYWORDS = ["python", "data", "api", "engineer", "developer", "backend", "web scraping"]

EMAIL_ENABLED = True  # Set to False to disable emails
SENDER_EMAIL = os.getenv("SENDER_EMAIL")  # Your Gmail address
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")


job_title_wwr = []
company_name_wwr = []
location_wwr = []


def scrape_all_jobs():
    """Scrape all 3 job boards and return combined list"""
    all_jobs = []

    # WeWorkRemotely
    for i in range(0, 5):
        wwr_url = f"https://weworkremotely.com/top-trending-remote-jobs?page={i}"
        response = requests.get(wwr_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        titles = soup.find_all("h3", class_="new-listing__header__title")
        companies = soup.find_all("p", class_="new-listing__company-name")
        locations = soup.find_all("p", class_="new-listing__company-headquarters")

        for i in range(len(titles)):
            all_jobs.append({
                'title': titles[i].text.strip(),
                'company': companies[i].text.strip(),
                'location': locations[i].text.strip(),
                'source': 'WeWorkRemotely'
            })

    # RemoteOK
    data = requests.get("https://remoteok.com/api").json()[1:]
    for job in data:
        all_jobs.append({
            'title': job.get('position', 'N/A'),
            'company': job.get('company', 'N/A'),
            'location': job.get('location', 'N/A'),
            'source': 'RemoteOK'
        })

    # Airbnb
    data = requests.get("https://boards-api.greenhouse.io/v1/boards/airbnb/jobs").json()['jobs']
    for job in data:
        all_jobs.append({
            'title': job.get('title', 'N/A'),
            'company': job.get('company_name', 'N/A'),
            'location': job.get('location', {}).get('name', 'N/A'),
            'source': 'Airbnb'
        })

    return all_jobs

# 2: Create unique fingerprint (detect duplicates)

def make_fingerprint(job):
    """Create unique ID for a job"""
    text = f"{job['company']}_{job['title']}_{job['location']}".lower()
    text = re.sub(r'[^a-z0-9]', '_', text)  # Remove special chars
    text = re.sub(r'(senior|junior|lead|manager)', '', text)  # Remove common words
    return re.sub(r'_+', '_', text)  # Clean up underscores

# STEP 3: Database operations

def setup_database():
    """Create database tables"""
    conn = sqlite3.connect('jobs.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY, fingerprint TEXT UNIQUE, title TEXT, 
        company TEXT, location TEXT, source TEXT, first_seen DATE, 
        last_seen DATE, is_active BOOLEAN)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS matches (
        job_id INTEGER, keyword TEXT, date DATE)''')
    conn.commit()
    conn.close()


def save_jobs(jobs):
    """Save jobs to database and check keywords"""
    conn = sqlite3.connect('jobs.db')
    today = datetime.now().strftime('%Y-%m-%d')
    new_count = 0
    matches_count = 0

    for job in jobs:
        fingerprint = make_fingerprint(job)
        existing = conn.execute('SELECT id FROM jobs WHERE fingerprint=?', (fingerprint,)).fetchone()

        if existing:
            # Update existing job
            conn.execute('UPDATE jobs SET last_seen=?, is_active=1 WHERE fingerprint=?', (today, fingerprint))
        else:
            # Insert new job
            conn.execute('INSERT INTO jobs VALUES (NULL,?,?,?,?,?,?,?,1)',
                         (fingerprint, job['title'], job['company'], job['location'], job['source'], today, today))
            job_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
            new_count += 1

            # Check keywords
            for keyword in KEYWORDS:
                if keyword.lower() in job['title'].lower():
                    conn.execute('INSERT INTO matches VALUES (?,?,?)', (job_id, keyword, today))
                    matches_count += 1

    # Mark closed jobs
    conn.execute('UPDATE jobs SET is_active=0 WHERE last_seen!=? AND is_active=1', (today,))

    conn.commit()
    conn.close()
    return new_count, matches_count

# STEP 4: Generate report

def generate_report():
    """Create HTML report of new matching jobs"""
    conn = sqlite3.connect('jobs.db')
    today = datetime.now().strftime('%Y-%m-%d')

    # Get new matching jobs
    results = conn.execute('''
        SELECT j.title, j.company, j.location, j.source, GROUP_CONCAT(m.keyword, ', ')
        FROM jobs j JOIN matches m ON j.id = m.job_id
        WHERE j.first_seen = ? GROUP BY j.id
    ''', (today,)).fetchall()

    # Get stats
    new_jobs = conn.execute('SELECT COUNT(*) FROM jobs WHERE first_seen=?', (today,)).fetchone()[0]
    closed_jobs = conn.execute('SELECT COUNT(*) FROM jobs WHERE is_active=0 AND last_seen!=?', (today,)).fetchone()[0]

    conn.close()

    # Build HTML
    html = f"""<html><body style="font-family: Arial;">
    <h1 style="background: #4CAF50; color: white; padding: 20px;">🔍 Job Scraper Report</h1>
    <div style="background: #f4f4f4; padding: 15px; margin: 20px;">
        <h2>📊 Summary</h2>
        <p><strong>{new_jobs}</strong> new jobs | <strong>{len(results)}</strong> matching keywords | <strong>{closed_jobs}</strong> closed</p>
    </div>
    <h2>🎯 New Matching Jobs ({len(results)})</h2>
    """

    for title, company, location, source, keywords in results[:20]:
        html += f"""<div style="border-left: 4px solid #4CAF50; padding: 15px; margin: 15px; background: #f9f9f9;">
        <h3 style="margin: 0;">{title}</h3>
        <p><strong>{company}</strong> | {location} | {source}<br>
        Keywords: {keywords}</p></div>"""

    html += "</body></html>"

    # Save and open
    os.makedirs('reports', exist_ok=True)
    filename = f"reports/jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    open(filename, 'w', encoding='utf-8').write(html)
    webbrowser.open('file://' + os.path.abspath(filename))

    return len(results), new_jobs, closed_jobs

# STEP 5: Export data

def export_csv():
    """Export to CSV"""
    import pandas as pd
    conn = sqlite3.connect('jobs.db')

    pd.read_sql('SELECT * FROM jobs WHERE is_active=1', conn).to_csv('active_jobs.csv', index=False)
    pd.read_sql('''SELECT j.title, j.company, j.location, j.source, m.keyword 
                   FROM jobs j JOIN matches m ON j.id=m.job_id WHERE j.is_active=1''',
                conn).to_csv('matching_jobs.csv', index=False)

    conn.close()

# MAIN: Run everything

# Delete old database to start fresh
if os.path.exists('jobs.db'):
    os.remove('jobs.db')
    print("🗑️  Old database deleted\n")

print("\n" + "=" * 60)
print("🔍 JOB SCRAPER STARTING")
print("=" * 60)

print("\n" + "=" * 60)
print("🔍 JOB SCRAPER STARTING")
print("=" * 60)

# 1. Scrape jobs
print("\n[1] Scraping 3 job boards...")
jobs = scrape_all_jobs()
print(f"    ✅ Found {len(jobs)} total jobs")

# 2. Remove duplicates
print("\n[2] Removing duplicates...")
unique_jobs = {make_fingerprint(j): j for j in jobs}.values()
print(f"    ✅ {len(unique_jobs)} unique jobs ({len(jobs) - len(unique_jobs)} duplicates)")

# 3. Save to database
print("\n[3] Saving to database...")
setup_database()
new, matches = save_jobs(list(unique_jobs))
print(f"    ✅ {new} new jobs, {matches} keyword matches")

# 4. Generate report
print("\n[4] Generating report...")
matched, total_new, closed = generate_report()
print(f"    ✅ Report created with {matched} matching jobs")
print(f"    🌐 Opening in browser...")

# 5. Export CSV
print("\n[5] Exporting to CSV...")
export_csv()
print(f"    ✅ Saved to active_jobs.csv and matching_jobs.csv")

# Summary
print("\n" + "=" * 60)
print("✅ JOB SCRAPER COMPLETE")
print("=" * 60)
print(f"📊 New: {total_new} | Matches: {matched} | Closed: {closed}")
print("=" * 60)