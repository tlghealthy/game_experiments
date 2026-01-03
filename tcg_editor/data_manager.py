import json
import os

class DataManager:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.cards = {}
        self.laws = {}
        self.enemies = {}
        self.encounters = {}
        
        # Ensure directories exist
        os.makedirs(os.path.join(data_dir, "cards"), exist_ok=True)
        os.makedirs(os.path.join(data_dir, "laws"), exist_ok=True)
        os.makedirs(os.path.join(data_dir, "enemies"), exist_ok=True)
        os.makedirs(os.path.join(data_dir, "encounters"), exist_ok=True)

    def load_all(self):
        self.cards = self._load_from_dir("cards")
        self.laws = self._load_from_dir("laws")
        self.enemies = self._load_from_dir("enemies")
        self.encounters = self._load_from_dir("encounters")

    def _load_from_dir(self, subdir):
        data_map = {}
        path = os.path.join(self.data_dir, subdir)
        if not os.path.exists(path):
            return data_map
            
        for filename in os.listdir(path):
            if filename.endswith(".json"):
                full_path = os.path.join(path, filename)
                try:
                    with open(full_path, "r") as f:
                        data = json.load(f)
                        if "id" in data:
                            data_map[data["id"]] = data
                except Exception as e:
                    print(f"Error loading {full_path}: {e}")
        return data_map

    def save_item(self, category, item_data):
        if "id" not in item_data:
            print("Error: Item missing ID")
            return
            
        item_id = item_data["id"]
        # Sanitize ID for filename
        filename = "".join([c if c.isalnum() or c in ".-_" else "_" for c in item_id]) + ".json"
        
        path = os.path.join(self.data_dir, category, filename)
        try:
            with open(path, "w") as f:
                json.dump(item_data, f, indent=2)
            
            # Update cache
            if category == "cards": self.cards[item_id] = item_data
            elif category == "laws": self.laws[item_id] = item_data
            elif category == "enemies": self.enemies[item_id] = item_data
            elif category == "encounters": self.encounters[item_id] = item_data
            
            print(f"Saved {category}/{filename}")
        except Exception as e:
            print(f"Error saving {path}: {e}")

    def create_default_card(self):
        return {
            "id": "card.new_card.v1",
            "name": "New Card",
            "owner_archetype": "hero.generic",
            "cost": { "ap": 1 },
            "target": { "kind": "enemy", "count": 1 },
            "tags": [],
            "effects": []
        }
    
    def create_default_law(self):
        return {
            "id": "law.new_law.v1",
            "name": "New Law",
            "scope": "global",
            "priority": 50,
            "upkeep": [],
            "listens_to": [],
            "mods": [],
            "breaks": []
        }

