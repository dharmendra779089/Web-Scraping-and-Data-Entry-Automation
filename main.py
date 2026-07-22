# --- IMPORTS ---
import os
import time
import traceback
import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, render_template, request
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service

app = Flask(__name__)

def scrape_zillow_listings():
    header = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36",
        "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8"
    }

    response = requests.get("https://appbrewery.github.io/Zillow-Clone/", headers=header)
    data = response.text
    soup = BeautifulSoup(data, "html.parser")

    all_link_elements = soup.select(".StyledPropertyCardDataWrapper a") 
    all_links = [link["href"] for link in all_link_elements] 

    all_address_elements = soup.select(".StyledPropertyCardDataWrapper address")
    all_addresses = [address.get_text().replace(" | ", " ").strip() for address in all_address_elements]

    all_price_elements = soup.select(".PropertyCardWrapper span")
    all_prices = [price.get_text().replace("/mo", "").split("+")[0] for price in all_price_elements if "$" in price.text]

    return all_links, all_addresses, all_prices

def run_automation():
    all_links, all_addresses, all_prices = scrape_zillow_listings()

    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_experimental_option("detach", True)
    chrome_options.page_load_strategy = 'eager'

    chromium_bin = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
    chromedriver_bin = os.environ.get("CHROMEDRIVER_PATH", "/usr/bin/chromedriver")

    if os.path.exists(chromium_bin):
        chrome_options.binary_location = chromium_bin

    if os.path.exists(chromedriver_bin):
        service = Service(executable_path=chromedriver_bin)
        driver = webdriver.Chrome(service=service, options=chrome_options)
    else:
        driver = webdriver.Chrome(options=chrome_options)

    driver.set_page_load_timeout(15) 

    FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLScCawMUDubmzrEjslcCVI0Vm7Zm897fFHbnd1PkyJyN24ujhQ/viewform?usp=sf_link"

    submitted_count = 0
    for n in range(len(all_links)):
        try:
            driver.get(FORM_URL)
        except TimeoutException:
            driver.execute_script("window.stop();")
            
        time.sleep(1)

        address = driver.find_element(by=By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[1]/div/div/div[2]/div/div[1]/div/div[1]/input')
        price = driver.find_element(by=By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[2]/div/div/div[2]/div/div[1]/div/div[1]/input')
        link = driver.find_element(by=By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[3]/div/div/div[2]/div/div[1]/div/div[1]/input')
        submit_button = driver.find_element(by=By.XPATH, value='//*[@id="mG61Hd"]/div[2]/div/div[3]/div[1]/div[1]/div')
        
        address.send_keys(all_addresses[n])
        price.send_keys(all_prices[n])
        link.send_keys(all_links[n])
        submit_button.click()
        submitted_count += 1
        
        time.sleep(0.5)

    driver.quit()
    return submitted_count

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/scrape")
def api_scrape():
    try:
        links, addresses, prices = scrape_zillow_listings()
        listings = []
        for i in range(min(len(links), len(addresses), len(prices))):
            listings.append({
                "address": addresses[i],
                "price": prices[i],
                "link": links[i]
            })
        return jsonify({"status": "success", "data": listings})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/run", methods=["GET"])
@app.route("/api/run", methods=["GET", "POST"])
def trigger_run():
    try:
        count = run_automation()
        return jsonify({
            "status": "success", 
            "count": count,
            "message": f"Successfully scraped & submitted {count} property entries into Google Form!"
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e)
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)