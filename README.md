# Auto-Scrolling Link Grabber

A robust, automated web scraper built with Python and Selenium that auto-scrolls down dynamically loading web pages (like infinite scroll galleries or feeds) and extracts all valid links, saving them to a text file.

<details>
<summary>On this page</summary>

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Disclaimer](#disclaimer)

</details>

## Features

- **Dynamic Content Loading**: Automatically scrolls to the bottom of the page, bypassing infinite scroll and lazy-loading mechanisms.
- **Smart Filtering**: Ignores junk links (like `/login`, `javascript:`, `#`, etc.) and strictly grabs absolute URLs belonging to the target domain.
- **Start/Stop Markers**: Ability to start and stop scraping when specific URLs are encountered.
- **Rich UI**: Real-time progress and logging in the terminal using the `rich` library.

## Prerequisites

- Python 3.8+
- Google Chrome installed on your system.

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/Rimsovannara/LinkGrabber.git
   cd LinkGrabber
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python LinkGrabber.py <URL> [OPTIONS]
```

### Arguments

- `url` (Required): The full URL of the website you want to grab links from.

**Optional Flags:**

- `-o`, `--output` : The name of the text file where links will be saved. (Default: `grabbed_links.txt`)
- `-t`, `--time` : Seconds to wait between scrolls for content to load. Increase this if the page loads slowly. (Default: `2.0`)
- `-m`, `--max` : Maximum number of scrolls to perform. `0` means infinite until the bottom is reached. (Default: `0`)
- `--start-after` : Start saving links only *after* this specific URL is found. Can be an absolute or relative URL.
- `-s`, `--stop-after` : Stop scraping immediately when this specific URL is found.

### Examples

**Basic Usage:**
Scrape all links from a page and save to the default file:
```bash
python LinkGrabber.py "https://www.youtube.com/channel/example"
```

**Custom Output and Slower Scroll:**
Save to `my_links.txt` and wait 3 seconds between scrolls:
```bash
python LinkGrabber.py "https://www.youtube.com/channel/example" \
  -o my_links.txt -t 3.0
```

**Resume Scraping / Set Boundaries:**
Start grabbing after a specific video and stop when another is reached:
```bash
python LinkGrabber.py "https://www.youtube.com/channel/example" \
  --start-after "/watch?v=12345" \
  --stop-after "/watch?v=67890"
```

## Disclaimer

This tool is intended for personal use and educational purposes. Please respect the terms of service of the websites you scrape.
