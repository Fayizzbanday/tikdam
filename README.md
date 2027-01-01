# TIKDAM // INTEL RECON

```text
  ┌─────────────────────────────────────────────────────────────┐
  │  TIKDAM // INTEL RECON  [v1.0.0]                            │
  │  AUTOMATED PROFILE RECONNAISSANCE & TARGET INTELLIGENCE     │
  │  by Fayizzbanday                                            │
  └─────────────────────────────────────────────────────────────┘
```

By [Fayizzbanday](https://github.com/Fayizzbanday) · Source: [github.com/Fayizzbanday/tikdam](https://github.com/Fayizzbanday/tikdam)

A lightweight, minimalist hacker-style Open Source Intelligence (OSINT) and profile analytics tool for Instagram data. Looks up public profiles by username, and analyzes recorded network captures (`.har`) and profile dumps (`.json`), generating cyberpunk ANSI terminal summaries and standalone interactive dark-mode HTML dashboards with maps and charts.

---

## ⚡ Key Capabilities

- **Contact & Footprint Discovery**: Extracts public business emails and phone numbers, deep-scans biographies for regex patterns (emails, phone numbers, WhatsApp, Telegram), and resolves `bio_links` arrays.
- **Geolocation & Travel History**: Scans posts for geotags (`name`, `lat`, `lng`) and plots an interactive Leaflet OpenStreetMap with dark-matter tiles and glowing markers.
- **Posting Rhythms & Chrono Analysis**: Maps post timestamps across 24-hour UTC intervals to generate activity histograms, identify peak windows, and infer probable timezones.
- **Collaborator & Entity Mapping**: Analyzes `@mentions` and in-photo `usertags` to rank closest contacts, along with top recurring `#hashtags`.
- **Engagement & Media Breakdown**: Calculates engagement averages and format ratios (Single Photos, Reels/Videos, and Multi-Image Carousels).

---

## 💻 Installation

Requires Python 3.8 or newer. Install globally or in a virtual environment.

### Clone and install

```bash
git clone https://github.com/Fayizzbanday/tikdam.git
cd tikdam
python3 -m pip install -e .
```

### Install directly from GitHub

```bash
python3 -m pip install "git+https://github.com/Fayizzbanday/tikdam.git"
```

### Virtual environment (recommended on PEP 668 systems)

```bash
git clone https://github.com/Fayizzbanday/tikdam.git
cd tikdam

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e .
```

### Windows

```powershell
py -3 -m pip install -e .
```

After installation, the `tikdam` command is available anywhere in your terminal.

### Run without installing

```bash
python3 -m tikdam.cli --demo
# or
python3 tikdam/cli.py --demo
```

### Verify

```bash
tikdam --help
```

---

## 🚀 Quick Usage

### 1. Look Up a Public Profile by Username
```bash
tikdam --username <username>
```
Fetches the public profile through Instagram's web profile endpoint and runs the full analysis. Instagram often blocks anonymous requests with a login wall — if that happens, capture the profile as a HAR (see below) and pass it with `-i`.

### 2. Run Demo Mode (Zero Setup Required)
Runs the bundled `sample_data.json` through the full pipeline. It ships empty, so drop your own exported profile JSON into `tikdam/sample_data.json` to try it out:

```bash
tikdam --demo
```
*(Or without installing: `python3 -m tikdam.cli --demo`)*

### 3. View the Interactive HTML Dashboard
```bash
open report.html
```

### 4. Analyze a Network Capture (`.har`)
1. Open Instagram in your browser with Developer Tools open (`F12` ➔ **Network** tab).
2. Browse the target profile and scroll through their posts.
3. Right-click the network list ➔ **Save all as HAR with content**.
4. Analyze the capture:
```bash
tikdam -i capture.har --html dashboard.html
```

### 5. Analyze an Exported JSON Profile Dump
```bash
tikdam -i profile.json --json metrics.json
```

---

## 📋 CLI Options

```text
usage: tikdam [-h] [-i INPUT] [--username USERNAME] [--demo] [--html HTML] [--json EXPORT_JSON] [--no-html]

Options:
  -h, --help            Show this help message and exit
  -i, --input INPUT     Path to input JSON file or .har capture
  --username USERNAME   Fetch and analyze a public Instagram profile by username
  --demo                Run with the bundled sample profile
  --html HTML           Path to export interactive HTML report (default: report.html)
  --json EXPORT_JSON    Path to export JSON intelligence metrics
  --no-html             Skip generating the HTML report
```

---

## 📁 Repository Structure

```text
tikdam/
├── pyproject.toml            # Modern Python packaging configuration
├── setup.py                  # Traditional setuptools installer
├── .gitignore                # Clean Git exclusion rules
├── README.md                 # Documentation and usage guide
└── tikdam/
    ├── __init__.py           # Package module export
    ├── cli.py                # CLI runner & argument handler
    ├── analyzer.py           # Core intelligence & HAR parser engine
    ├── report_generator.py   # Hacker terminal printer & Leaflet/Chart.js builder
    └── sample_data.json      # Placeholder input for demo mode (ships empty)
```

---

## 👤 Author

**Fayiz Banday** — [@Fayizzbanday](https://github.com/Fayizzbanday)

- GitHub: [github.com/Fayizzbanday](https://github.com/Fayizzbanday)
- Repository: [github.com/Fayizzbanday/tikdam](https://github.com/Fayizzbanday/tikdam)
- Issues: [github.com/Fayizzbanday/tikdam/issues](https://github.com/Fayizzbanday/tikdam/issues)

---

## 🔒 Security & Privacy Notice

- **Public Data Only**: Instagram's backend never transmits private registration phone numbers or emails to client apps or browsers. This tool only parses data that the user or business has publicly configured or explicitly shared.
- **Local Processing**: All analysis runs locally on your machine with standard Python libraries. No credentials or data are sent to third-party servers.
- **Dashboard Assets**: The generated HTML report loads Leaflet, Chart.js, and fonts from public CDNs when opened, so an internet connection is needed for the map and charts to render.
