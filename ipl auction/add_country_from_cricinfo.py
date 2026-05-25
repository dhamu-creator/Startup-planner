import pandas as pd
import requests
from bs4 import BeautifulSoup
import time

# ========== FILE PATHS ==========
INPUT_CSV = r"C:\Users\HP\Downloads\IPL_PLAYER_MASTER_STATS.csv"
OUTPUT_CSV = r"C:\Users\HP\Downloads\IPL_PLAYER_MASTER_STATS_WITH_COUNTRY.csv"

# ========== SEARCH PLAYER ==========
def get_profile_url(player_name):
    search_url = f"https://search.espncricinfo.com/ci/content/player/search.html?search={player_name.replace(' ', '+')}"
    try:
        r = requests.get(search_url, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        first = soup.select_one("a.ColumnistSmryLink")
        if first:
            return "https://www.espncricinfo.com" + first['href']
    except:
        return None
    return None

# ========== EXTRACT COUNTRY ==========
def extract_country(profile_url):
    try:
        r = requests.get(profile_url, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.select_one("h3.PlayerHeader__Country")
        if tag:
            return tag.text.strip()
    except:
        return None
    return None

# ========== MAIN PROCESS ==========
df = pd.read_csv(INPUT_CSV)
total = len(df)
updated = []

print("🚀 Fetching player countries...\n")

for i, row in df.iterrows():
    name = row["player"]
    print(f"[{i+1}/{total}] Searching: {name}")

    url = get_profile_url(name)
    if url:
        country = extract_country(url)
        row["country"] = country if country else "Unknown"
    else:
        row["country"] = "Unknown"

    updated.append(row)
    time.sleep(1)  # polite delay

# ========== SAVE ==========
new_df = pd.DataFrame(updated)
new_df.to_csv(OUTPUT_CSV, index=False)

print("\n✅ DONE MACHII!")
print("📁 File saved at:")
print(OUTPUT_CSV)
