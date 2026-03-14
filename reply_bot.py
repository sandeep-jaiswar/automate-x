import time
import random
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from twitter_browser import TwitterBrowser

REPLY_LINK = "https://x.com/heyaaramkhor/status/2031739665636876409?s=20"
MIN_REFRESH_INTERVAL = 120 # 2 minutes
MAX_REFRESH_INTERVAL = 300 # 5 minutes
REPLY_PROBABILITY = 0.7  # 70% chance to reply to a post

def main():
    load_dotenv()
    browser = TwitterBrowser(headless=False)
    replied_ids = set()

    try:
        if not browser.login():
            print("Login failed. Exiting.")
            return

        print("Starting Feed Reply Bot...")    
        last_refresh = datetime.now()
        current_refresh_interval = random.randint(MIN_REFRESH_INTERVAL, MAX_REFRESH_INTERVAL)

        while True:
            # Check if it's time to refresh
            if (datetime.now() - last_refresh).total_seconds() > current_refresh_interval:
                print(f"\nRefreshing page after {current_refresh_interval}s...")
                browser.driver.get("https://x.com/home")
                browser.idle_wait(5, 10)
                last_refresh = datetime.now()
                current_refresh_interval = random.randint(MIN_REFRESH_INTERVAL, MAX_REFRESH_INTERVAL)

            # Scrape feed
            articles = browser.get_feed_tweets()
            print(f"Found {len(articles)} posts in feed.")

            for article in articles:
                tweet_id = browser.get_tweet_id(article)
                
                if not tweet_id or tweet_id in replied_ids:
                    continue

                # Stochastic reply: skip some posts to look less like a bot
                if random.random() > REPLY_PROBABILITY:
                    print(f"Skipping tweet ID {tweet_id} (stochastic skip)")
                    continue

                print(f"Replying to tweet ID: {tweet_id}")
                success = browser.reply_to_tweet(article, REPLY_LINK)
                
                if success:
                    replied_ids.add(tweet_id)
                
                # Randomized gap between replies (5-15 seconds for more realism)
                gap = random.uniform(5.0, 15.0)
                time.sleep(gap)

                # Human-like organic behavior occasionally
                if random.random() < 0.4:
                    print("Performing organic browsing action...")
                    browser.human_scroll()
                    browser.idle_wait(2, 5)

            # Wait before next scan with jitter
            browser.idle_wait(10, 20)

    except KeyboardInterrupt:
        print("Stopping bot...")
    except Exception as e:
        print(f"Unexpected error in reply bot: {e}")
    finally:
        browser.close()

if __name__ == "__main__":
    main()
