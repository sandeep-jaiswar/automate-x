import time
import os
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains



from datetime import datetime, timedelta, timezone

class TwitterBrowser:
    def __init__(self, headless=False):
        options = uc.ChromeOptions()
        if headless:
            options.add_argument("--headless")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-gpu")
        
        self.driver = uc.Chrome(options=options, version_main=145)
        self.wait = WebDriverWait(self.driver, 15)
        self.actions = ActionChains(self.driver)

    def human_type(self, element, text, click_first=True):
        """Types text into an element with human-like speed and occasional typos."""
        if click_first:
            element.click()
            time.sleep(random.uniform(0.5, 1.0))
        
        for char in text:
            # Occasional typo (approx 2% chance)
            if random.random() < 0.02 and len(char) > 0:
                wrong_char = random.choice("abcdefghijklmnopqrstuvwxyz")
                element.send_keys(wrong_char)
                time.sleep(random.uniform(0.1, 0.3))
                element.send_keys(Keys.BACKSPACE)
                time.sleep(random.uniform(0.2, 0.4))
            
            element.send_keys(char)
            # Variable delay between keystrokes
            time.sleep(random.uniform(0.05, 0.25))
        
        time.sleep(random.uniform(0.5, 1.2))

    def human_scroll(self, amount=None):
        """Performs a human-like scroll with variable speed."""
        if amount is None:
            amount = random.randint(300, 800)
        
        # Scroll in small chunks to look smoother/more natural
        chunks = random.randint(5, 10)
        chunk_size = amount // chunks
        
        for _ in range(chunks):
            self.driver.execute_script(f"window.scrollBy(0, {chunk_size});")
            time.sleep(random.uniform(0.1, 0.3))
        
        time.sleep(random.uniform(0.5, 1.5))

    def idle_wait(self, min_sec=2, max_sec=5):
        """Simulates a human 'reading' or idling on a page."""
        duration = random.uniform(min_sec, max_sec)
        print(f"Idling for {duration:.2f}s...")
        
        start_time = time.time()
        while time.time() - start_time < duration:
            # Occasionally move mouse slightly
            if random.random() < 0.3:
                # Move to a random offset from the current position if possible, 
                # or just perform a small move
                try:
                    self.actions.move_by_offset(random.randint(-10, 10), random.randint(-10, 10)).perform()
                except:
                    pass
            
            # Occasionally scroll a tiny bit
            if random.random() < 0.1:
                self.driver.execute_script(f"window.scrollBy(0, {random.randint(-50, 50)});")
            
            time.sleep(random.uniform(0.5, 1.5))

    def login(self):
        username = os.getenv("TWITTER_USERNAME")
        password = os.getenv("TWITTER_PASSWORD")
        email = os.getenv("TWITTER_EMAIL")

        if not username or not password:
            print("Error: TWITTER_USERNAME or TWITTER_PASSWORD not set in .env")
            return False

        print("Navigating to login page...")
        self.driver.get("https://twitter.com/i/flow/login")
        time.sleep(5)

        try:
            # Step 1: Username
            print("Entering username...")
            username_input = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@autocomplete='username']")))
            username_input.clear()
            self.human_type(username_input, username, click_first=False)
            
            print("Clicking Next button...")
            try:
                next_selectors = [
                    "//span[text()='Next']",
                    "//div[@role='button']//span[text()='Next']",
                    "//div[@data-testid='NextButton']",
                    "//span[text()='Log in']"
                ]
                
                next_clicked = False
                for selector in next_selectors:
                    try:
                        btn = WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable((By.XPATH, selector)))
                        if btn.is_displayed():
                            btn.click()
                            next_clicked = True
                            print(f"Clicked Next using selector: {selector}")
                            break
                    except:
                        continue
                
                if not next_clicked:
                    print("Could not find Next button, falling back to Enter key")
                    username_input.send_keys(Keys.RETURN)
            except Exception as e:
                print(f"Error clicking Next: {e}")
                username_input.send_keys(Keys.RETURN)

            time.sleep(random.uniform(3, 5)) 

            # Detect where we are
            # 1. Verification?
            # 2. Password?
            
            page_source = self.driver.page_source.lower()
            
            if "phone number or email address" in page_source or "verify your identity" in page_source:
                print("Verification requested...")
                try:
                    input_field = self.driver.find_element(By.TAG_NAME, "input")
                    input_field.send_keys(email)
                    print(f"Entered email: {email}")
                    time.sleep(1)
                    input_field.send_keys(Keys.RETURN)
                    time.sleep(5)
                except Exception as e:
                    print(f"Error during verification step: {e}")

            # Step 3: Password
            print("Looking for password field...")
            try:
                # Wait a bit for animations to settle
                time.sleep(2)
                password_input = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@name='password']")))
                print("Password field found.")
                password_input.clear()
                self.human_type(password_input, password, click_first=False)
                
                print("Submitting password...")
                password_input.send_keys(Keys.RETURN)
                    
            except TimeoutException:
                print("Password field not found. Did we fail to leave step 1?")
                raise Exception("Could not find password field")

            # Wait for home timeline
            print("Waiting for Home timeline...")
            self.wait.until(EC.presence_of_element_located((By.XPATH, "//a[@href='/home']")))
            print("Login successful!")
            return True

        except Exception as e:
            print(f"Login failed: {e}")
            self.driver.save_screenshot("login_error.png")
            return False 

    # Re-writing get_latest_tweets with new logic
    def get_latest_tweets(self, target_username):
        """
        Goes to target user's profile and scrapes valid tweets.
        Filters:
        - Must be within last 3 days.
        - Must be <= 280 characters.
        Returns a list of dicts: {'id': str, 'text': str, 'url': str}
        """
        print(f"Navigating to {target_username}...")
        self.driver.get(f"https://twitter.com/{target_username}")
        time.sleep(5) # Wait for load

        try:
            # Wait for articles
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
            articles = self.driver.find_elements(By.TAG_NAME, "article")
            
            tweets = []
            now = datetime.now(timezone.utc)
            three_days_ago = now - timedelta(days=3)

            for article in articles[:10]: # Check top 10 to find enough valid ones
                try:
                    # Text extraction
                    text_element = article.find_element(By.XPATH, ".//div[@lang]")
                    text = text_element.text
                    
                    # Length Filter
                    if len(text) > 280:
                        print(f"Skipping tweet (too long: {len(text)} chars)")
                        continue

                    # Time extraction
                    time_element = article.find_element(By.TAG_NAME, "time")
                    dt_str = time_element.get_attribute("datetime")
                    # Format usually: 2023-10-27T10:00:00.000Z
                    tweet_dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
                    
                    # Date Filter
                    if tweet_dt < three_days_ago:
                        print(f"Skipping tweet (too old: {tweet_dt})")
                        continue

                    # URL/ID extraction
                    link_element = time_element.find_element(By.XPATH, "..")
                    url = link_element.get_attribute("href")
                    
                    if target_username.lower() not in url.lower():
                        continue 

                    tweet_id = url.split("/")[-1]
                    tweets.append({"id": tweet_id, "text": text, "url": url})
                except Exception as e:
                    # print(f"Error parsing tweet: {e}")
                    continue
            
            return tweets
        except TimeoutException:
            print(f"No tweets found for {target_username}")
            return []

    def post_tweet(self, text):
        print(f"Posting new tweet: {text[:50]}...")
        
        self.driver.get("https://twitter.com/compose/tweet")
        time.sleep(5)

        try:
            # Try to find the compose text area using data-testid from HTML dump
            text_area_selectors = [
                "//div[@role='dialog']//div[@data-testid='tweetTextarea_0']",
                "//div[@role='dialog']//div[@role='textbox']",
                "//div[@data-testid='tweetTextarea_0']"
            ]
            
            text_area = None
            for selector in text_area_selectors:
                try:
                    text_area = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    break
                except:
                    continue
            
            if not text_area:
                raise Exception("Could not find tweet text area")

            # Click and wait to ensure focus
            text_area.click()
            time.sleep(random.uniform(1, 2))
            
            # Type the text with human-like behavior
            self.human_type(text_area, text, click_first=False)
            
            # Click Tweet button inside the dialog
            tweet_button_selectors = [
                "//div[@role='dialog']//div[@data-testid='tweetButton']",
                "//div[@data-testid='tweetButton']",
                "//span[text()='Post']"
            ]
            
            tweet_button = None
            for selector in tweet_button_selectors:
                try:
                    tweet_button = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    break
                except:
                    continue
            
            if not tweet_button:
                raise Exception("Could not find post button")
                
            tweet_button.click()
            
            print("Posted successfully")
            time.sleep(3) # Wait for post to complete
            return True
        except Exception as e:
            print(f"Failed to post tweet: {e}")
            self.driver.save_screenshot("post_error.png")
            with open("post_error.html", "w") as f:
                f.write(self.driver.page_source)
            return False

    def get_feed_tweets(self):
        """
        Scrapes tweets from the home feed.
        Returns a list of article elements.
        """
        print("Scraping home feed...")
        try:
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
            return self.driver.find_elements(By.TAG_NAME, "article")
        except TimeoutException:
            print("No tweets found in feed.")
            return []

    def reply_to_tweet(self, article, text):
        """
        Replies to a specific tweet element (article).
        """
        try:
            # Find reply button within this article using various possible selectors
            reply_button = None
            selectors = [
                ".//div[@data-testid='reply']",
                ".//button[@data-testid='reply']",
                ".//*[contains(@aria-label, 'Reply') or contains(@aria-label, 'reply')]",
                ".//div[@role='button' and contains(@aria-label, 'Reply')]"
            ]
            
            for selector in selectors:
                try:
                    reply_button = article.find_element(By.XPATH, selector)
                    if reply_button.is_displayed():
                        break
                except:
                    continue
            
            if not reply_button:
                raise Exception("Could not find reply button with any selector")
            
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", reply_button)
            time.sleep(1)
            
            # Use JS to click if element is obscured
            try:
                reply_button.click()
            except:
                self.driver.execute_script("arguments[0].click();", reply_button)
            
            # Wait for the reply dialog/textbox
            reply_text_area_selectors = [
                "//div[@role='dialog']//div[@data-testid='tweetTextarea_0']",
                "//div[@role='dialog']//div[@role='textbox']",
                "//div[@data-testid='tweetTextarea_0']"
            ]
            
            reply_text_area = None
            for selector in reply_text_area_selectors:
                try:
                    reply_text_area = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    break
                except:
                    continue

            if not reply_text_area:
                # Try clicking the article again if dialog didn't open
                print("Dialog might not have opened, retry clicking article...")
                article.click()
                time.sleep(2)
                reply_text_area = self.wait.until(EC.element_to_be_clickable((By.XPATH, reply_text_area_selectors[0])))

            reply_text_area.click()
            time.sleep(1)
            self.human_type(reply_text_area, text, click_first=False)
            
            # Click the Reply button
            reply_submit = None
            submit_selectors = [
                 "//div[@data-testid='tweetButton']",
                 "//div[@data-testid='tweetButtonInline']",
                 "//button[@data-testid='tweetButton']",
                 "//*[@data-testid='tweetButton']",
                 "//div[@role='button']//span[translate(text(), 'REPLY', 'reply')='reply']",
                 "//div[@role='button' and @aria-label='Reply']"
            ]
            
            for selector in submit_selectors:
                try:
                    # Short wait for each selector
                    reply_submit = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable((By.XPATH, selector)))
                    if reply_submit:
                        break
                except:
                    continue
            
            if not reply_submit:
                # Last ditch: try to find anything that looks like a tweet button
                try:
                    reply_submit = self.driver.find_element(By.XPATH, "//div[contains(@data-testid, 'tweetButton')]")
                except:
                    raise Exception("Could not find Reply submit button")

            try:
                reply_submit.click()
            except:
                self.driver.execute_script("arguments[0].click();", reply_submit)
            
            print("Replied successfully!")
            time.sleep(3) # Wait for the dialog to disappear
            return True
        except Exception as e:
            print(f"Failed to reply to tweet: {e}")
            self.driver.save_screenshot("reply_error.png")
            # Close dialog if open
            try:
                close_button = self.driver.find_element(By.XPATH, "//div[@role='dialog']//div[@aria-label='Close']")
                close_button.click()
            except:
                pass
            return False

    def get_tweet_id(self, article):
        """
        Extracts the tweet ID from an article element.
        """
        try:
            time_element = article.find_element(By.TAG_NAME, "time")
            link_element = time_element.find_element(By.XPATH, "..")
            url = link_element.get_attribute("href")
            return url.split("/")[-1]
        except:
            return None


    def close(self):
        self.driver.quit()
