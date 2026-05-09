import os
import sys
import argparse
import time
from urllib.parse import urlparse, urljoin
import re

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    from bs4 import BeautifulSoup
    from rich.console import Console
    from rich.progress import Progress, SpinnerColumn, TextColumn
except ImportError:
    print("[Error] Missing dependencies. Please install them by running:")
    print("pip install selenium webdriver-manager beautifulsoup4 rich")
    sys.exit(1)

console = Console()

def is_valid_link(href, domain, base_url):
    """Filter to ensure we only grab valid, absolute links belonging to the domain, avoiding junk."""
    if not href:
        return False
    if href.startswith('javascript:') or href.startswith('mailto:') or href.startswith('#'):
        return False
        
    full_url = urljoin(base_url, href)
    parsed = urlparse(full_url)
    
    # Check if the domain matches to avoid external links
    if domain not in parsed.netloc:
        return False
        
    # Exclude common junk links (login, signup, legal, etc.)
    exclude_keywords = ['/login', '/register', '/privacy', '/contact', '/terms', '/signup', '?returnUrl']
    for keyword in exclude_keywords:
        if keyword in full_url.lower():
            return False
            
    return full_url

def scroll_and_grab(target_url, output_file, scroll_pause_time=2.0, max_scrolls=0, start_after="", stop_after=""):
    console.print(f"\n[cyan][Scraper][/cyan] Initializing background browser for: {target_url}")
    
    chrome_options = Options()
    # chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--log-level=3")  # Suppress generic webdriver logs
    
    # Try to reduce detection
    chrome_options.page_load_strategy = 'normal'
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.get(target_url)
        time.sleep(3)
    except Exception as e:
        console.print(f"[red][Error][/red] Failed to start Chrome or load URL: {e}")
        return

    domain = urlparse(target_url).netloc
    extracted_links = set()
    
    console.print("[cyan][Scraper][/cyan] Page loaded! Beginning Auto-Scroll...\n")
    
    last_height = driver.execute_script("return Math.max(document.body.scrollHeight, document.querySelector('main') ? document.querySelector('main').scrollHeight : 0)")
    scroll_attempts = 0
    max_retries = 3
    scroll_count = 0

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            task = progress.add_task("[cyan]Scrolling to load all links...", total=None)

            found_start_link = False if start_after else True

            while True:
                # Scroll BOTH window and potential <main> container (fixes Angular/SPA scroll bugs)
                driver.execute_script("""
                    window.scrollTo(0, document.body.scrollHeight);
                    if (document.querySelector('main')) {
                        document.querySelector('main').scrollTo(0, document.querySelector('main').scrollHeight);
                    }
                """)
                time.sleep(scroll_pause_time)
                
                # Extract links dynamically during scrolling just in case elements disappear
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                found_stop_link = False
                for a_tag in soup.find_all('a'):
                    href = a_tag.get('href')
                    valid_url = is_valid_link(href, domain, target_url)
                    if valid_url:
                        if not found_start_link:
                            if valid_url == start_after:
                                found_start_link = True
                                extracted_links.add(valid_url)
                        else:
                            extracted_links.add(valid_url)
                        
                        if stop_after and valid_url == stop_after:
                            found_stop_link = True
                
                # Print status update
                progress.update(task, description=f"[cyan]Scrolled {scroll_count} times... Found {len(extracted_links)} aggregate links so far.")

                if found_stop_link:
                    console.print(f"\n[yellow][Stop Condition][/yellow] Found stop link: {stop_after}. Stopping scroll...")
                    break

                new_height = driver.execute_script("return Math.max(document.body.scrollHeight, document.querySelector('main') ? document.querySelector('main').scrollHeight : 0)")
                
                if new_height == last_height:
                    scroll_attempts += 1
                    if scroll_attempts >= max_retries:
                        break
                    time.sleep(1) # Extra wait time before retry
                else:
                    scroll_attempts = 0
                    last_height = new_height

                scroll_count += 1
                
                # Optional maximum limit
                if max_scrolls > 0 and scroll_count >= max_scrolls:
                    console.print(f"\n[yellow][Warning][/yellow] Reached the maximum scroll limit of {max_scrolls}.")
                    break

    except KeyboardInterrupt:
        console.print("\n[yellow][Warning][/yellow] Manual interrupt detected. Stopping scroll and saving what we have...")
    except Exception as e:
        console.print(f"\n[red][Error][/red] An error occurred during scrolling: {e}")
    finally:
        console.print("[cyan][Scraper][/cyan] Scrolling complete! Shutting down browser...")
        try:
             driver.quit()
        except:
             pass

    links_to_save = extracted_links

    # Save to Text File
    if links_to_save:
        with open(output_file, 'w', encoding='utf-8') as f:
            for link in sorted(list(links_to_save)):
                f.write(f"{link}\n")
        console.print(f"\n[bold green][Success][/bold green] Wow! Successfully grabbed [bold]{len(links_to_save)}[/bold] unique links!")
        console.print(f"[bold green][Success][/bold green] Saved directly to: [bold]{output_file}[/bold]")
    else:
        console.print("\n[red][Failed][/red] Could not find any valid links on this page.")

def main():
    parser = argparse.ArgumentParser(description="Auto-Scrolling Link Grabber Tool")
    parser.add_argument("url", help="The Website URL you want to grab links from (e.g. https://www.youtube.com/channel/example)")
    parser.add_argument("-o", "--output", default="grabbed_links.txt", help="Name of the text file to save links (default: grabbed_links.txt)")
    parser.add_argument("-t", "--time", type=float, default=2.0, help="Seconds to wait between scrolls for content to load (default: 2.0)")
    parser.add_argument("-m", "--max", type=int, default=0, help="Maximum number of times to scroll down (default: 0 = infinite until bottom)")
    parser.add_argument("--start-after", type=str, default="", help="Start grabbing after this specific link is found")
    parser.add_argument("-s", "--stop-after", type=str, default="", help="Stop grabbing after this specific link is found")

    args = parser.parse_args()
    
    # Resolve absolute path if user just provided a filename
    output_path = os.path.abspath(args.output)
    
    target_url = args.url.strip()
    start_url = urljoin(target_url, args.start_after.strip()) if args.start_after else ""
    stop_url = urljoin(target_url, args.stop_after.strip()) if args.stop_after else ""
    
    scroll_and_grab(target_url, output_path, args.time, args.max, start_url, stop_url)

if __name__ == "__main__":
    main()
