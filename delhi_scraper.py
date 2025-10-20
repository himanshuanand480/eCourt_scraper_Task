import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

# --- Configuration ---
# Direct URL for the Rouse Avenue Court Complex Cause List
ROUSE_AVENUE_URL = "https://delhi.dcourts.gov.in/cause-list-rouse-avenue-court-complex/"

# Create a folder to save the downloaded PDFs
DOWNLOAD_DIR = os.path.join(os.getcwd(), "delhi_downloads")
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)


def download_delhi_cause_lists():
    """
    This function directly scrapes the Rouse Avenue page and downloads all PDFs.
    """
    print(f"📁 Accessing: {ROUSE_AVENUE_URL}")

    try:
        # Use a header to mimic a real browser visit
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

        # 1. Fetch the webpage content
        response = requests.get(ROUSE_AVENUE_URL, headers=headers, timeout=20)
        response.raise_for_status()  # This will raise an error for bad responses (like 404, 500)

        # 2. Parse the HTML with BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')

        # 3. Find all links (<a> tags) on the page
        all_links = soup.find_all('a')

        pdf_links = []
        for link in all_links:
            # Check if the link has an 'href' and if it ends with '.pdf'
            if 'href' in link.attrs and link['href'].lower().endswith('.pdf'):
                # Make sure the link is a full URL
                full_url = urljoin(ROUSE_AVENUE_URL, link['href'])
                pdf_links.append(full_url)

        if not pdf_links:
            print("❌ No PDF cause lists found on the page.")
            return

        print(f"✅ Found {len(pdf_links)} PDF cause lists. Starting download...")

        # 4. Loop through the PDF links and download each file
        for i, pdf_url in enumerate(pdf_links):
            try:
                # Get the filename from the URL
                filename = os.path.join(DOWNLOAD_DIR, pdf_url.split('/')[-1])
                print(f"Downloading ({i + 1}/{len(pdf_links)}): {filename}...")

                pdf_response = requests.get(pdf_url, headers=headers, timeout=30)
                pdf_response.raise_for_status()

                with open(filename, 'wb') as f:
                    f.write(pdf_response.content)

                time.sleep(1)  # Be polite to the server, wait a second between downloads

            except requests.exceptions.RequestException as e:
                print(f"   -> Failed to download {pdf_url}. Error: {e}")

        print(f"\n🎉 All downloads complete! Files are in the '{DOWNLOAD_DIR}' folder.")

    except requests.exceptions.RequestException as e:
        print(
            f"Error: Could not connect to the Delhi Courts website. Please check the URL and your connection. Details: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


# --- Run the Scraper ---
if __name__ == "__main__":
    download_delhi_cause_lists()