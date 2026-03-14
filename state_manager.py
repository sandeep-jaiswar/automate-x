import json
import os

class StateManager:
    def __init__(self, state_file):
        self.state_file = state_file
        self.state = self._load_state()

    def _load_state(self):
        if not os.path.exists(self.state_file):
            return {}
        try:
            with open(self.state_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def get_last_seen_id(self, username):
        return self.state.get(username)

    def update_last_seen_id(self, username, tweet_id):
        self.state[username] = tweet_id
        self._save_state()

    def _save_state(self):
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=4)
