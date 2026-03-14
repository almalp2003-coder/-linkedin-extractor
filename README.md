# 🔍 LinkedIn Post Extractor
### Find every LinkedIn post mentioning smhaaz and Adya AI — in one click

---

## 🗂️ What's in this project?

```
linkedin-extractor/
│
├── app.py              ← The main file. Run this to start the app.
│
├── src/
│   ├── scraper.py      ← Talks to SerpAPI and fetches LinkedIn posts
│   └── exporter.py     ← Saves the results as CSV or Excel
│
├── requirements.txt    ← The list of Python packages you need to install
└── README.md           ← This file you're reading right now
```

**That's it. Just 3 Python files + this README.**

---

## 🚀 How to run it (step by step)

### Step 1 — Make sure Python is installed
Go to https://python.org/downloads and download Python 3.11 or newer.

⚠️ During the install, tick the box that says **"Add Python to PATH"**  
(This lets you run Python from your terminal/command prompt)

### Step 2 — Open your terminal
- **Mac**: Press Cmd+Space, type "Terminal", hit Enter
- **Windows**: Press the Windows key, type "cmd", hit Enter

### Step 3 — Go to the project folder
Type this in the terminal (replace the path with where you put the folder):
```
cd Desktop/linkedin-extractor
```

### Step 4 — Install the required packages
```
pip install -r requirements.txt
```
This installs 4 packages: streamlit, requests, pandas, openpyxl

### Step 5 — Get your free SerpAPI key
1. Go to https://serpapi.com
2. Click "Sign Up" — it's free, no credit card needed
3. After signing up, go to your dashboard
4. Copy your API key (it looks like a long random string)

### Step 6 — Run the app!
```
streamlit run app.py
```
Your browser will open automatically at **http://localhost:8501** 🎉

---

## 🧑‍💻 How to use the app

1. **Paste your SerpAPI key** in the left sidebar
2. **Check the names** — it's pre-filled with "smhaaz" and "Adya AI" but you can change them
3. **Pick a time range** — default is last 6 months
4. **Click Run Search** — wait a few seconds
5. **Browse the results** — use the tabs to filter by person or company
6. **Download** — hit the CSV or Excel button to save your results

> No API key yet? Click **"Load Demo Data"** to see the app in action right now!

---

## ❓ Common Questions

**Q: Why can't I just scrape LinkedIn directly?**  
LinkedIn blocks bots aggressively. SerpAPI searches Google instead (which already has LinkedIn indexed), so it's legal and reliable.

**Q: How many searches do I get for free?**  
100 per month. Each time you click "Run Search" it uses 3 searches (one for your name, one for the company, one for both together). So you get about 33 full runs per month for free.

**Q: Will it find every single post?**  
Only public posts that Google has indexed. Private posts or very new posts (posted in the last day or two) may not show up yet.

**Q: I got a "ModuleNotFoundError" error. What do I do?**  
Run `pip install -r requirements.txt` again in your terminal.

**Q: The app opened but I see "Nothing here yet". Is that normal?**  
Yes! That's the empty state. Either click "Load Demo Data" to preview, or add your API key and click "Run Search".

---

## 🧩 How the 3 files work together

```
You click "Run Search" in the browser
         ↓
app.py receives the click
         ↓
app.py calls scraper.py with your settings
         ↓
scraper.py sends 3 searches to SerpAPI
         ↓
SerpAPI searches Google → returns JSON results
         ↓
scraper.py cleans up the results → returns a list
         ↓
app.py displays the list on screen
         ↓
You click "Download" → exporter.py creates the file
```

---

*Built with Python · Streamlit · SerpAPI — smhaaz × Adya AI · 2026*
