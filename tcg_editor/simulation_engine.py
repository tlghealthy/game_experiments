import random
import copy

class CombatState:
    def __init__(self, seed=None):
        self.seed = seed if seed is not None else random.randint(0, 999999)
        self.rng = random.Random(self.seed)
        
        self.turn = 1
        self.phase = "setup" # setup, player_start, player_main, player_end, enemy_turn
        
        # Entities: ID -> Data
        self.entities = {} 
        
        # Zones: EntityID -> { "hand": [], "deck": [], "discard": [], "play_area": [] }
        # Items in zones are CardInstances
        self.zones = {}
        
        self.active_laws = []
        self.log = []

    def add_entity(self, entity_id, def_data, team="enemy"):
        self.entities[entity_id] = {
            "id": entity_id,
            "def": def_data,
            "team": team,
            "stats": {
                "hp": def_data.get("stats", {}).get("hp", 30),
                "max_hp": def_data.get("stats", {}).get("hp", 30),
                "ap": 0,
                "max_ap": 3,
                "guard": 0
            },
            "statuses": {}
        }
        self.zones[entity_id] = {
            "hand": [],
            "deck": [],
            "discard": [],
            "play_area": []
        }

    def log_event(self, msg):
        self.log.append(f"[T{self.turn}] {msg}")

class EventPipeline:
    def __init__(self, state):
        self.state = state
        self.listeners = [] # list of { "event_type": str, "priority": int, "callback": func }

    def register_listener(self, event_type, callback, priority=0):
        self.listeners.append({
            "event_type": event_type,
            "callback": callback,
            "priority": priority
        })
        self.listeners.sort(key=lambda x: x["priority"], reverse=True)

    def trigger(self, event_type, payload):
        event = {
            "type": event_type,
            "payload": payload,
            "cancelled": False
        }
        
        # 1. Pre-process listeners (Laws, Statuses)
        for listener in self.listeners:
            if listener["event_type"] == event_type or listener["event_type"] == "*":
                # Listeners can modify event payload or cancel it
                listener["callback"](event, self.state)
                if event["cancelled"]:
                    self.state.log_event(f"Event {event_type} cancelled.")
                    return event
        
        # 2. Execute Default Logic (The "Engine" rules)
        self._execute_core_logic(event)
        
        return event

    def _execute_core_logic(self, event):
        etype = event["type"]
        p = event["payload"]
        state = self.state
        
        if etype == "start_combat":
            state.phase = "player_start"
            state.log_event("Combat Started")
            self.trigger("start_turn", {"entity": "player"}) # Assumption: single player "player"
            
        elif etype == "start_turn":
            entity_id = p["entity"]
            state.log_event(f"Turn Start: {entity_id}")
            # Reset AP
            if entity_id in state.entities:
                state.entities[entity_id]["stats"]["ap"] = state.entities[entity_id]["stats"]["max_ap"]
                state.entities[entity_id]["stats"]["guard"] = 0 # Decay guard?
            # Draw
            self.trigger("draw_cards", {"entity": entity_id, "count": 5})
            
        elif etype == "draw_cards":
            entity = p["entity"]
            count = p["count"]
            deck = state.zones[entity]["deck"]
            hand = state.zones[entity]["hand"]
            discard = state.zones[entity]["discard"]
            
            drawn = 0
            for _ in range(count):
                if not deck:
                    if discard:
                        state.log_event(f"{entity} shuffles discard into deck.")
                        deck.extend(discard)
                        discard.clear()
                        state.rng.shuffle(deck)
                    else:
                        break # Fatigue?
                
                if deck:
                    card = deck.pop()
                    hand.append(card)
                    drawn += 1
            
            state.log_event(f"{entity} drew {drawn} cards.")
            
        elif etype == "play_card":
            # Pay cost, move to discard/play_area, trigger effects
            card_instance = p["card"]
            owner_id = p["owner"]
            target_id = p.get("target")
            
            # Check AP
            cost = card_instance.get("cost", {}).get("ap", 0)
            current_ap = state.entities[owner_id]["stats"]["ap"]
            
            if current_ap >= cost:
                state.entities[owner_id]["stats"]["ap"] -= cost
                state.log_event(f"{owner_id} plays {card_instance['name']}")
                
                # Move from hand
                hand = state.zones[owner_id]["hand"]
                if card_instance in hand:
                    hand.remove(card_instance)
                    state.zones[owner_id]["discard"].append(card_instance) # Simplified
                
                # Execute effects
                for effect in card_instance.get("effects", []):
                    self.trigger("resolve_effect", {
                        "op": effect["op"], 
                        "args": effect.get("args", {}),
                        "source": owner_id,
                        "target": target_id
                    })
            else:
                state.log_event("Not enough AP!")
                
        elif etype == "resolve_effect":
            op = p["op"]
            args = p["args"]
            source = p["source"]
            target = p.get("target")
            
            if op == "deal_damage":
                amount = args.get("amount", 0)
                if target and target in state.entities:
                    self.trigger("take_damage", {"target": target, "amount": amount, "source": source})
            elif op == "gain_guard":
                amount = args.get("amount", 0)
                if source in state.entities:
                    state.entities[source]["stats"]["guard"] += amount
                    state.log_event(f"{source} gained {amount} Guard.")
            
        elif etype == "take_damage":
            target = p["target"]
            amount = p["amount"]
            
            if target in state.entities:
                stats = state.entities[target]["stats"]
                # Guard logic
                guard = stats.get("guard", 0)
                blocked = min(guard, amount)
                stats["guard"] -= blocked
                damage = amount - blocked
                
                if damage > 0:
                    stats["hp"] -= damage
                    state.log_event(f"{target} took {damage} damage ({blocked} blocked). HP: {stats['hp']}")
                else:
                    state.log_event(f"{target} blocked all damage.")
                    
        elif etype == "end_turn":
            state.log_event("Turn End")
            # Discard hand?
            # Start enemy turn?
            pass

class SimulationManager:
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.state = CombatState()
        self.pipeline = EventPipeline(self.state)
        
    def setup_test_battle(self):
        # Create Player
        self.state.add_entity("player", {"name": "Hero", "stats": {"hp": 50}}, team="player")
        
        # Add test deck
        deck = []
        for _ in range(10):
            # Pick a random card def
            import random
            if self.data_manager.cards:
                card_def = random.choice(list(self.data_manager.cards.values()))
                # Clone it to make an instance
                instance = copy.deepcopy(card_def)
                instance["uid"] = f"c_{random.randint(0,100000)}"
                deck.append(instance)
        
        self.state.zones["player"]["deck"] = deck
        
        # Create Enemy
        self.state.add_entity("enemy", {"name": "Dummy", "stats": {"hp": 100}}, team="enemy")
        
        self.pipeline.trigger("start_combat", {})
        
    def step(self):
        # For debugging, maybe just trigger next phase or something
        pass

