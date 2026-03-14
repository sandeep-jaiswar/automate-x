import time
import os
from dotenv import load_dotenv
from config import SOURCE_ACCOUNTS, FETCH_INTERVAL, STATE_FILE
from twitter_browser import TwitterBrowser
from state_manager import StateManager

def main():
    # Load environment variables
    load_dotenv()
    
    # Initialize State Manager
    state_manager = StateManager(STATE_FILE)
    
    # Initialize Browser
    # Set headless=False to see it working, set True for background
    browser = TwitterBrowser(headless=False) 

    try:
        if not browser.login():
            print("Login failed. Exiting.")
            return

        print(f"Starting Twitter Automation Bot (Browser Mode)...")
        print(f"Monitoring accounts: {', '.join(SOURCE_ACCOUNTS)}")

        while True:
            print("\nStarting fetch loop...")
            
            for username in SOURCE_ACCOUNTS:
                print(f"Checking {username}...")
                tweets = browser.get_latest_tweets(username)
                
                # Check for new tweets
                last_seen_id = state_manager.get_last_seen_id(username)
                
                # Filter new tweets (Simple check logic: if ID > last_seen or just see if ID != last_seen)
                # Since IDs are roughly chronological, we can just check if we've seen it.
                # But to be safe, we'll just process anything that isn't the EXACT last one we saw? 
                # Twitter IDs are sortable. 
                
                # Better logic: Check if tweet_id is new.
                # Note: This simple logic assumes we check often enough not to miss many.
                
                new_tweets_to_process = []
                for tweet in tweets:
                    if str(tweet['id']) == str(last_seen_id):
                        break # Reached already seen tweets
                    new_tweets_to_process.append(tweet)
                
                # Process oldest to newest
                for tweet in reversed(new_tweets_to_process):
                    print(f"  New Tweet found: {tweet['text'][:50]}...")
                    # Copy content and post as new tweet
                    success = browser.post_tweet(tweet['text'])
                    
                    if success:
                        state_manager.update_last_seen_id(username, tweet['id'])
                        time.sleep(random.uniform(10, 20)) # Randomized wait between posts
                    else:
                        print(f"  Failed to post.")
                
                # Dynamic organic pause between accounts
                if random.random() < 0.3:
                    print(f"Taking a short break after checking {username}...")
                    browser.human_scroll()
                    browser.idle_wait(5, 15)

            current_fetch_interval = random.randint(int(FETCH_INTERVAL * 0.8), int(FETCH_INTERVAL * 1.2))
            print(f"Sleeping for {current_fetch_interval} seconds...")
            time.sleep(current_fetch_interval)

    except KeyboardInterrupt:
        print("Stopping bot...")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        browser.close()

if __name__ == "__main__":
    main()
