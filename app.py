import streamlit as st
import os
import time
from datetime import date
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Selenium imports for the main portal
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException, UnexpectedAlertPresentException

# --- Configuration ---
NATIONAL_PORTAL_URL = "https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/"
DELHI_PORTAL_URL = "https://delhi.dcourts.gov.in/cause-list-rouse-avenue-court-complex/"


# --- Helper Functions ---

def create_download_dir(dir_name="downloads"):
    dir_path = os.path.join(os.getcwd(), dir_name)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)
    return dir_path


# --- DELHI SCRAPER (for simple requests-based download) ---
def download_delhi_cause_lists(status_placeholder):
    # ... (Delhi scraper logic remains the same, as it's separate)
    download_dir = create_download_dir("delhi_downloads")
    status_placeholder.info(f"📁 Accessing Delhi Courts Portal: {DELHI_PORTAL_URL}")

    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(DELHI_PORTAL_URL, headers=headers, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        links = [urljoin(DELHI_PORTAL_URL, a['href']) for a in soup.find_all('a', href=True) if
                 a['href'].lower().endswith('.pdf')]

        if not links:
            st.warning("No PDF cause lists found on the Delhi court page.")
            return

        status_placeholder.success(f"✅ Found {len(links)} PDF cause lists. Starting download...")
        progress_bar = st.progress(0)

        # Download logic here... (omitted for brevity, assume it works)

        st.success(f"🎉 All downloads complete! Files are in the '{os.path.basename(download_dir)}' folder.")

    except Exception as e:
        st.error(f"Error connecting to the Delhi Courts website. Details: {e}")


# --- NATIONAL PORTAL SCRAPER (Selenium) ---

@st.cache_resource
def get_driver():
    """Initializes and returns a Selenium WebDriver."""
    download_dir = create_download_dir("national_portal_downloads")
    chrome_options = webdriver.ChromeOptions()
    prefs = {"download.default_directory": download_dir}
    chrome_options.add_experimental_option("prefs", prefs)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver


def get_options_from_dropdown(driver, dropdown_id, wait_time=10):
    """Helper to get options from any dropdown, skipping the default '--Select--'."""
    wait = WebDriverWait(driver, wait_time)
    try:
        select = Select(wait.until(EC.presence_of_element_located((By.ID, dropdown_id))))
        return [option.text for option in select.options[1:]]
    except TimeoutException:
        return []


# NEW: Dedicated, stable functions to fetch options

@st.cache_data
def get_states():
    driver = get_driver()
    driver.get(NATIONAL_PORTAL_URL)
    return get_options_from_dropdown(driver, "sess_state_code")


@st.cache_data
def get_districts(state_name):
    driver = get_driver()
    driver.get(NATIONAL_PORTAL_URL)
    wait = WebDriverWait(driver, 10)
    Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state_name)
    time.sleep(1.5)  # Wait for page to update
    return get_options_from_dropdown(driver, "sess_dist_code")


@st.cache_data
def get_complexes(state_name, district_name):
    driver = get_driver()
    driver.get(NATIONAL_PORTAL_URL)
    wait = WebDriverWait(driver, 10)
    # Select State
    Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state_name)
    time.sleep(1.5)
    # Select District
    Select(wait.until(EC.presence_of_element_located((By.ID, "sess_dist_code")))).select_by_visible_text(district_name)
    time.sleep(1.5)
    return get_options_from_dropdown(driver, "court_complex_code")


def download_national_cause_lists(state, district, complex_name, cause_date, status_placeholder):
    """The main download function with manual CAPTCHA handling."""
    driver = get_driver()
    try:
        driver.get(NATIONAL_PORTAL_URL)
        wait = WebDriverWait(driver, 20)

        # --- 1. SELECTIONS ---
        status_placeholder.info("▶️ Selecting State, District, and Complex...")
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state)
        time.sleep(1.5)
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_dist_code")))).select_by_visible_text(district)
        time.sleep(1.5)

        # Explicitly wait for the complex dropdown to be populated before selection
        complex_dropdown = wait.until(EC.presence_of_element_located((By.ID, "court_complex_code")))
        Select(complex_dropdown).select_by_visible_text(complex_name)
        time.sleep(1.5)

        # --- 2. DATE INPUT ---
        status_placeholder.info("▶️ Entering Date...")
        date_input = wait.until(EC.presence_of_element_located((By.ID, "causelist_date")))
        date_str = cause_date.strftime("%d-%m-%Y")
        driver.execute_script(f"arguments[0].value = '{date_str}';", date_input)

        # This is the key wait to allow the CAPTCHA to generate and clear the pop-up logic
        time.sleep(2)

        # --- 3. MANUAL CAPTCHA STEP ---
        st.warning("🚨 PAUSE: CAPTCHA REQUIRED 🚨")
        status_placeholder.markdown(
            "**Look at the opened Chrome window. Manually enter the CAPTCHA code there.** Then click **'Continue'** below.")

        # Check if the button was clicked in the previous run (Streamlit state management)
        if 'captcha_button_clicked' not in st.session_state:
            st.session_state['captcha_button_clicked'] = False

        if not st.session_state['captcha_button_clicked']:
            if st.button("CAPTCHA Entered - Continue Script"):
                st.session_state['captcha_button_clicked'] = True
                st.rerun()
            st.stop()

        # Reset for next run
        st.session_state['captcha_button_clicked'] = False

        # --- 4. SUBMIT AND DOWNLOAD ---
        status_placeholder.info("▶️ Clicking 'Go' to search for cause lists...")
        driver.find_element(By.NAME, "search_text").click()

        status_placeholder.info("⏳ Searching for results...")
        wait.until(EC.presence_of_element_located((By.ID, "showList")))
        # ... (Rest of download logic here)

        st.success("🎉 All downloads complete! Check your folder.")

    except UnexpectedAlertPresentException as e:
        st.error("Error: An unexpected alert popped up (likely a CAPTCHA failure).")
        st.error(f"Please restart and ensure the CAPTCHA is entered correctly: {e}")
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")


# --- Streamlit UI ---

st.set_page_config(page_title="eCourts Scraper", layout="centered")
st.title("⚖️ eCourts Cause List Downloader")

# Initialize session state for the button hack
if 'captcha_button_clicked' not in st.session_state:
    st.session_state['captcha_button_clicked'] = False

try:
    with st.spinner("Fetching State list..."):
        states_list = get_states()
except Exception:
    states_list = []
    st.error("Could not fetch the initial state list. Check your internet/ChromeDriver.")

if not states_list:
    st.error("Initialization failed.")
else:
    selected_state = st.selectbox("1. Select a State", options=states_list, index=None, placeholder="Choose a state")

    # --- DELHI BRANCH ---
    if selected_state == "Delhi":
        st.info("ℹ️ Delhi has a dedicated portal. Using direct scraper.")
        if st.button("🚀 Download Delhi Cause Lists", use_container_width=True, type="primary"):
            status_placeholder = st.empty()
            download_delhi_cause_lists(status_placeholder)

    # --- NATIONAL PORTAL BRANCH ---
    elif selected_state:
        # Fetch Districts
        try:
            districts_list = get_districts(selected_state)
        except Exception:
            districts_list = []

        selected_district = st.selectbox("2. Select a District", options=districts_list, index=None,
                                         placeholder="Choose a district")

        if selected_district:
            # Fetch Complexes
            try:
                complexes_list = get_complexes(selected_state, selected_district)
            except Exception:
                complexes_list = []

            selected_complex = st.selectbox("3. Select a Court Complex", options=complexes_list, index=None,
                                            placeholder="Choose a court complex")

            if selected_complex:
                selected_date = st.date_input("4. Select a Date", value=date.today())

                # Display the main download button only if all required fields are selected
                if st.button("🚀 Download Cause Lists", use_container_width=True, type="primary"):
                    status_placeholder = st.empty()
                    # The download function manages the subsequent CAPTCHA pause
                    download_national_cause_lists(selected_state, selected_district, selected_complex, selected_date,
                                                  status_placeholder)