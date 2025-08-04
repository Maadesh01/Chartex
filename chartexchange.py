import requests
from bs4 import BeautifulSoup
from datetime import datetime, time as dtime
import time
import csv
import os

def get_chartexchange_table(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find("table")
        if not table:
            raise Exception("Table not found on page.")

        rows = table.find_all("tr")[1:]  # Skip table header
        data = []

        for row in rows:
            cols = row.find_all("td")
            if len(cols) >= 5:
                symbol = cols[1].text.strip()
                price = cols[2].text.strip()
                after_hours_change = cols[3].text.strip()
                regular_hours_change = cols[4].text.strip()
                data.append({
                    "Symbol": symbol,
                    "Price": price,
                    "After-Hours %": after_hours_change,
                    "Change %": regular_hours_change
                })

        return data

    except Exception as e:
        print(f"[{datetime.now()}] ❌ Error scraping {url}: {e}")
        return []

def save_to_csv(folder_name, data):
    if not data:
        return
    os.makedirs(folder_name, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"{folder_name}/{timestamp}.csv"

    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

    print(f"✅ Data saved to {filename}")

def is_after_hours():
    # After-hours time range in IST: 1:45 AM to 6:00 AM
    now = datetime.now().time()
    return dtime(1, 45) <= now <= dtime(6, 0)

if __name__ == "__main__":
    gainers_url = "https://chartexchange.com/screener/after-hours-gainers/"
    losers_url = "https://chartexchange.com/screener/after-hours-losers/"

    while True:
        now = datetime.now()
        print(f"\n⏰ Checking at {now.strftime('%Y-%m-%d %H:%M:%S')}...")

        if is_after_hours():
            print("==================== Scraping After Hours Data ====================")
            gainers = get_chartexchange_table(gainers_url)
            losers = get_chartexchange_table(losers_url)

            save_to_csv("gainers", gainers)
            save_to_csv("losers", losers)
        else:
            print("⛔ Not after-hours. Sleeping...")

        time.sleep(600)  # Sleep for 10 minutes
