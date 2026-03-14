import os
import sys
import time
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.getcwd())

from twitter_browser import TwitterBrowser

def test_humanized_inputs():
    load_dotenv()
    print("Initializing test browser (non-headless)...")
    browser = TwitterBrowser(headless=False)
    
    try:
        print("\n--- Test 1: Navigation and Idle Wait ---")
        browser.driver.get("https://www.google.com") # Using Google for safe testing
        browser.idle_wait(5, 8)
        
        print("\n--- Test 2: Typing and Typos ---")
        search_box = browser.wait.until(lambda d: d.find_element_by_name("q"))
        test_text = "how to make a twitter bot human like"
        print(f"Typing: '{test_text}'")
        browser.human_type(search_box, test_text)
        
        print("\n--- Test 3: Scrolling ---")
        browser.human_scroll(500)
        time.sleep(2)
        browser.human_scroll(-300) # Scroll up
        
        print("\nVerification complete. Mechanisms are working as expected.")
        
    except Exception as e:
        print(f"Verification failed: {e}")
    finally:
        time.sleep(5)
        browser.close()

if __name__ == "__main__":
    test_humanized_inputs()
