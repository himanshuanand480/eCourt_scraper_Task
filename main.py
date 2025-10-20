import streamlit as st
import os
import time
from datetime import date
import logging

# Selenium imports
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoAlertPresentException

# --- Configuration ---
ECOURTS_URL = "https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/"
DOWNLOAD_DIR = os.path.join(os.getcwd(), "downloads")
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# --- ONLY ONE WEBDRIVER PER SESSION ---
def get_driver():
    if "driver" not in st.session_state:
        chrome_options = webdriver.ChromeOptions()
        prefs = {"download.default_directory": DOWNLOAD_DIR, "safebrowsing.enabled": "false"}
        chrome_options.add_experimental_option("prefs", prefs)
        # Uncomment to run without showing browser window:
        # chrome_options.add_argument("--headless=new")
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        st.session_state.driver = driver
    return st.session_state.driver

def handle_initial_alert(driver, timeout=8):
    try:
        WebDriverWait(driver, timeout).until(EC.alert_is_present())
        alert = driver.switch_to.alert
        alert.accept()
    except Exception:
        pass  # No alert is fine!

def get_options_from_dropdown(driver, dropdown_id):
    try:
        wait = WebDriverWait(driver, 30)
        dropdown_element = wait.until(EC.presence_of_element_located((By.ID, dropdown_id)))
        select = Select(dropdown_element)
        options = [option.text for option in select.options[1:]]  # skip "--Select--"
        return options
    except Exception as e:
        logging.error(f"Error getting options from {dropdown_id}: {e}")
        st.warning(f"Could not load options for dropdown {dropdown_id}.")
        print("ERROR:", e)
        return []

def get_states():
    driver = get_driver()
    driver.get(ECOURTS_URL)
    handle_initial_alert(driver)
    time.sleep(4)
    return get_options_from_dropdown(driver, "sess_state_code")

def get_districts(state_name):
    driver = get_driver()
    driver.get(ECOURTS_URL)
    handle_initial_alert(driver)
    wait = WebDriverWait(driver, 30)
    try:
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sess_dist_code")).options) > 1)
        time.sleep(2)
        return get_options_from_dropdown(driver, "sess_dist_code")
    except Exception as e:
        st.error(f"Could not fetch districts. Error: {e}")
        print("ERROR:", e)
        logging.error(f"Error in get_districts: {e}", exc_info=True)
        return []

def get_establishments(state_name, district_name):
    driver = get_driver()
    driver.get(ECOURTS_URL)
    handle_initial_alert(driver)
    wait = WebDriverWait(driver, 30)
    try:
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sess_dist_code")).options) > 1)
        Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text(district_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sel_est_code")).options) > 1)
        time.sleep(2)
        return get_options_from_dropdown(driver, "sel_est_code")
    except Exception as e:
        st.error(f"Could not fetch establishments. Error: {e}")
        print("ERROR:", e)
        logging.error(f"Error in get_establishments: {e}", exc_info=True)
        return []

def get_complexes(state_name, district_name, establishment_name):
    driver = get_driver()
    driver.get(ECOURTS_URL)
    handle_initial_alert(driver)
    wait = WebDriverWait(driver, 30)
    try:
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sess_dist_code")).options) > 1)
        Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text(district_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sel_est_code")).options) > 1)
        Select(driver.find_element(By.ID, "sel_est_code")).select_by_visible_text(establishment_name)
        time.sleep(4)
        wait.until(lambda d: len(Select(d.find_element(By.ID, "court_complex_code")).options) > 1)
        time.sleep(2)
        return get_options_from_dropdown(driver, "court_complex_code")
    except Exception as e:
        st.error(f"Could not fetch court complexes. Error: {e}")
        print("ERROR:", e)
        logging.error(f"Error in get_complexes: {e}", exc_info=True)
        return []

def download_cause_lists(state, district, establishment, complex_name, cause_date):
    try:
        driver = get_driver()
        driver.get(ECOURTS_URL)
        handle_initial_alert(driver)
        wait = WebDriverWait(driver, 30)

        status_placeholder = st.empty()

        status_placeholder.info("▶️ Selecting State...")
        Select(wait.until(EC.presence_of_element_located((By.ID, "sess_state_code")))).select_by_visible_text(state)
        time.sleep(3)

        status_placeholder.info("▶️ Loading Districts...")
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sess_dist_code")).options) > 1)
        status_placeholder.info("▶️ Selecting District...")
        Select(driver.find_element(By.ID, "sess_dist_code")).select_by_visible_text(district)
        time.sleep(3)

        status_placeholder.info("▶️ Loading Establishments...")
        wait.until(lambda d: len(Select(d.find_element(By.ID, "sel_est_code")).options) > 1)
        status_placeholder.info("▶️ Selecting Court Establishment...")
        Select(driver.find_element(By.ID, "sel_est_code")).select_by_visible_text(establishment)
        time.sleep(3)

        status_placeholder.info("▶️ Loading Court Complexes...")
        wait.until(lambda d: len(Select(d.find_element(By.ID, "court_complex_code")).options) > 1)
        status_placeholder.info("▶️ Selecting Court Complex...")
        Select(driver.find_element(By.ID, "court_complex_code")).select_by_visible_text(complex_name)
        time.sleep(2)

        # Enter the date
        date_input = driver.find_element(By.ID, "causelist_date")
        date_str = cause_date.strftime("%d-%m-%Y")
        driver.execute_script(f"arguments[0].value = '{date_str}';", date_input)
        time.sleep(1)

        # Click "Go"
        driver.find_element(By.NAME, "search_text").click()

        status_placeholder.info("⏳ Searching for cause lists...")

        wait.until(EC.presence_of_element_located((By.ID, "showList")))
        cause_list_rows = driver.find_elements(By.XPATH, "//table[@id='showList']/tbody/tr")

        if not cause_list_rows or (len(cause_list_rows) == 1 and "No Record Found" in cause_list_rows[0].text):
            st.warning("No cause lists found for the selected date.")
            status_placeholder.empty()
            return

        total_lists = len(cause_list_rows)
        st.write(f"Found {total_lists} cause lists. Starting download...")
        progress_bar = st.progress(0)

        for i, row in enumerate(cause_list_rows):
            try:
                judge_name = row.find_element(By.XPATH, ".//td[2]").text.strip()
                pdf_button = row.find_element(By.XPATH, ".//td[7]/button")
                if "No Record Found" in judge_name:
                    continue
                status_placeholder.info(f"Downloading ({i + 1}/{total_lists}): {judge_name}")
                pdf_button.click()
                time.sleep(3)
                progress_bar.progress((i + 1) / total_lists)
            except Exception as e:
                st.error(f"Could not download list for: {judge_name}. Skipping. Error: {e}")

        status_placeholder.empty()
        progress_bar.empty()
        st.success(f"✅ Download complete! All files are saved in the '{DOWNLOAD_DIR}' folder.")
        st.balloons()
    except Exception as e:
        st.error(f"An error occurred: {e}")
        print("ERROR:", e)
        logging.error(f"Fatal error in download_cause_lists: {e}", exc_info=True)

# --- Streamlit UI ---
st.set_page_config(page_title="eCourts Scraper", layout="centered")
st.title("🏛️ eCourts Cause List Downloader")
st.info(f"This app downloads all cause lists. Files will be saved to: `{DOWNLOAD_DIR}`")

try:
    with st.spinner("Fetching list of states from eCourts..."):
        states_list = get_states()
    if not states_list:
        st.error("Failed to load states. Please check your internet connection and refresh.")
        st.stop()

    selected_state = st.selectbox("1. Select a State", options=states_list, index=None, placeholder="Choose a state")

    if selected_state:
        with st.spinner("Fetching districts..."):
            districts_list = get_districts(selected_state)
        selected_district = st.selectbox("2. Select a District", options=districts_list, index=None, placeholder="Choose a district")

        if selected_district:
            with st.spinner("Fetching court establishments..."):
                establishments_list = get_establishments(selected_state, selected_district)
            selected_establishment = st.selectbox("3. Select a Court Establishment", options=establishments_list, index=None, placeholder="Choose an establishment")

            if selected_establishment:
                with st.spinner("Fetching court complexes..."):
                    complexes_list = get_complexes(selected_state, selected_district, selected_establishment)
                selected_complex = st.selectbox("4. Select a Court Complex", options=complexes_list, index=None, placeholder="Choose a court complex")

                if selected_complex:
                    selected_date = st.date_input("5. Select a Date", value=date.today())

                    if st.button("🚀 Download Cause Lists", use_container_width=True, type="primary"):
                        download_cause_lists(selected_state, selected_district, selected_establishment, selected_complex, selected_date)
except Exception as e:
    st.error(f"An initial error occurred: {e}")
    print("ERROR:", e)
    logging.error(f"Fatal error in Streamlit UI: {e}", exc_info=True)
