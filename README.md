# eCourts Cause List Scraper

A simple web application built with Python, Streamlit, and Selenium to scrape and download daily cause lists (court schedules) from the Indian eCourts services website.

## 🎯 Features

-   **Simple Web Interface:** An easy-to-use web UI built with Streamlit.
-   **Real-Time Data:** Fetches States, Districts, and Court Complexes directly from the eCourts website and caches them for speed.
-   **Date Selection:** Allows the user to select any date to download the cause list.
-   **Bulk PDF Downloads:** Implements the bonus feature to download all available cause lists for every judge in a selected court complex for a given day.
-   **Live Feedback:** Provides real-time status updates and a progress bar during the download process.

## ⚙️ Technology Stack

-   **Python:** Core programming language.
-   **Streamlit:** For creating the interactive web user interface.
-   **Selenium:** For automating web browser interaction to handle the dynamic JavaScript-heavy website.
-   **webdriver-manager:** For automatically managing the browser driver.

## 🚀 How to Run the Application

### Prerequisites

-   Python 3.8+
-   Google Chrome browser installed on your system.

### 1. Clone the Repository

Clone this project to your local machine.
```bash
git clone <your-github-repository-url>
cd <repository-folder-name>