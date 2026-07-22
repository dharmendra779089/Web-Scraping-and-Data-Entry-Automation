# --- IMPORTS ---

# Import BeautifulSoup to parse the HTML code we get back from the website
from bs4 import BeautifulSoup
# Import the requests library to make HTTP requests (like GET) to fetch the web page content
import requests
# Import the main webdriver module from Selenium to control the Chrome browser
from selenium import webdriver
# Import 'By' to specify how we will locate elements on the Google Form (e.g., by XPath)
from selenium.webdriver.common.by import By
# Import a specific exception to catch situations where the web page takes too long to load
from selenium.common.exceptions import TimeoutException
# Import the time module so we can pause the script, giving the browser time to load pages
import time

# ==========================================
# PART 1: Scrape Zillow-Clone for Property Data
# ==========================================

# Define HTTP headers to mimic a real web browser. This helps prevent the website from blocking our script as a bot.
header = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8"
}

# Send a GET request to the target URL (the Zillow-clone site) and pass our custom headers
response = requests.get("https://appbrewery.github.io/Zillow-Clone/", headers=header)
# Extract the raw HTML text from the response object
data = response.text
# Create a BeautifulSoup object to parse the raw HTML using the standard "html.parser"
soup = BeautifulSoup(data, "html.parser")

# --- SCRAPING LINKS ---
# Use a CSS selector to find all anchor <a> tags that are inside an element with the class "StyledPropertyCardDataWrapper"
all_link_elements = soup.select(".StyledPropertyCardDataWrapper a") 
# Use a list comprehension to extract just the "href" attribute (the actual URL string) from every link element we found
all_links = [link["href"] for link in all_link_elements] 
# Print the total number of links found to verify our scrape was successful
print(f"There are {len(all_links)} links to individual listings in total.")

# --- SCRAPING ADDRESSES ---
# Use a CSS selector to find all <address> tags inside the specific wrapper class
all_address_elements = soup.select(".StyledPropertyCardDataWrapper address")
# Extract the text from each address element, replace the vertical pipe separator " | " with a space, 
# and use strip() to remove any invisible whitespace or newline characters from the start/end
all_addresses = [address.get_text().replace(" | ", " ").strip() for address in all_address_elements]
# Print the total number of cleaned addresses
print(f"Scraped {len(all_addresses)} addresses.")

# --- SCRAPING PRICES ---
# Use a CSS selector to find all <span> tags (which hold the prices) inside the "PropertyCardWrapper"
all_price_elements = soup.select(".PropertyCardWrapper span")
# Extract the text from the price. If it has a dollar sign "$", replace the "/mo" string with nothing, 
# split the string at the "+" sign, and take the first part [0] to get a clean "$X,XXX" format
all_prices = [price.get_text().replace("/mo", "").split("+")[0] for price in all_price_elements if "$" in price.text]
# Print the total number of cleaned prices
print(f"Scraped {len(all_prices)} prices.")

# ==========================================
# PART 2: Fill in the Google Form using Selenium
# ==========================================

# Create an options object to customize how the Chrome browser launches
chrome_options = webdriver.ChromeOptions()
# Add options for headless/cloud execution (e.g. Render/Linux container support)
chrome_options.add_argument("--headless=new")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_experimental_option("detach", True)

# FIX 1: Change the page load strategy. 'Eager' tells Selenium to stop waiting once the basic HTML loads, 
# rather than waiting for all background scripts, images, and trackers to finish (which causes timeouts).
chrome_options.page_load_strategy = 'eager'

# Initialize the Chrome webdriver using our customized options
driver = webdriver.Chrome(options=chrome_options)

# FIX 2: Set a hard limit on how long the driver should wait for a page to load (15 seconds instead of the default 120)
driver.set_page_load_timeout(15) 

# FIX 3: Store the direct, public link to the Google Form (avoiding the slower 'editor' view)
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLScCawMUDubmzrEjslcCVI0Vm7Zm897fFHbnd1PkyJyN24ujhQ/viewform?usp=sf_link"

# Loop through the data we scraped. We use range(len(all_links)) so 'n' goes from 0 up to the total number of items
for n in range(len(all_links)):
    # Try to execute the code inside the block
    try:
        # Tell the browser to navigate to the Google Form URL
        driver.get(FORM_URL)
    # If the page takes longer than 15 seconds, Selenium throws a TimeoutException
    except TimeoutException:
        # FIX 4: When it times out, execute a snippet of JavaScript directly in the browser to force it to stop loading assets. 
        # This allows our script to proceed to the next step because the form fields are likely already visible.
        driver.execute_script("window.stop();")
        
    # Pause for 2 seconds to ensure the form fields are fully rendered on the screen
    time.sleep(2)

    # --- LOCATING FORM FIELDS ---
    # Find the input box for the "Address" question by navigating down its specific XML path (XPath)
    address = driver.find_element(by=By.XPATH, 
                        value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[1]/div/div/div[2]/div/div[1]/div/div[1]/input')
    # Find the input box for the "Price" question using its XPath
    price = driver.find_element(by=By.XPATH, 
                        value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[2]/div/div/div[2]/div/div[1]/div/div[1]/input')
    # Find the input box for the "Link" question using its XPath
    link = driver.find_element(by=By.XPATH, 
                        value='//*[@id="mG61Hd"]/div[2]/div/div[2]/div[3]/div/div/div[2]/div/div[1]/div/div[1]/input')
    # Find the "Submit" button at the bottom of the form using its XPath
    submit_button = driver.find_element(by=By.XPATH, 
                        value='//*[@id="mG61Hd"]/div[2]/div/div[3]/div[1]/div[1]/div')
    
    # --- FILLING AND SUBMITTING ---
    # Type the scraped address at index 'n' into the address input box
    address.send_keys(all_addresses[n])
    # Type the scraped price at index 'n' into the price input box
    price.send_keys(all_prices[n])
    # Type the scraped link at index 'n' into the link input box
    link.send_keys(all_links[n])
    # Simulate a mouse click on the submit button
    submit_button.click()
    
    # Pause for 1 second before the loop restarts to avoid overwhelming the Google server with rapid-fire submissions
    time.sleep(1)

# Once the loop has finished processing every item, print a success message to the console
print("Finished submitting all entries!")