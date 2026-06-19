# 🏠 Zillow Scraping & Data Entry Automation

An automated Python script that scrapes rental property listings from a Zillow-clone website and automatically inputs the extracted data (addresses, prices, and links) into a Google Form using browser automation.

This project was built to practice web scraping with **BeautifulSoup** and browser automation with **Selenium WebDriver**.

## 🚀 Features

* **Data Extraction:** Scrapes a real estate website to gather property links, clean addresses, and formatted prices.
* **Data Cleaning:** Automatically parses raw HTML text to remove unwanted characters (like `/mo`, `+`, `|`, and whitespace).
* **Automated Data Entry:** Uses Selenium to open a Google Form and automatically fill out and submit the fields for every scraped property.
* **Timeout Handling:** Implements an `eager` page load strategy and dynamic JavaScript execution (`window.stop()`) to bypass Google Form's notorious background-tracker timeouts.

## 🛠️ Tech Stack

* **Python 3.x**
* **BeautifulSoup4** (HTML Parsing)
* **Requests** (HTTP requests)
* **Selenium** (Browser Automation)

## 📋 Prerequisites

Before running this script, you will need:

1. **Python** installed on your machine.
2. **Google Chrome** browser installed.
3. Your own **Google Form** (optional, but recommended if you want to capture the data yourself).
   * Create a form with three "Short Answer" questions: Address, Price, and Link.

## ⚙️ Installation & Setup

**1. Clone the repository:**
```bash
git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
cd your-repo-name
