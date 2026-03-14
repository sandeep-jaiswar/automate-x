# Configuration for the Twitter Bot

# List of Twitter usernames to monitor (without the @ symbol)
SOURCE_ACCOUNTS = [
    "BRICSinfo",
    "ftfinancenews",
    "FoxNews",
    "CNBC",
    "Reuters",
    "DeItaone"
]

# Time to wait (in seconds) between loops to check for new tweets
# 15 minutes = 900 seconds. This helps avoid rate limits.
FETCH_INTERVAL = 900 

# State file path
STATE_FILE = "bot_state.json"
