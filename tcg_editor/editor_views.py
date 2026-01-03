from ui_system import Panel, Button, Label, TextInput, ScrollView, Dropdown, Checkbox, TagInput, UIElement
from simulation_engine import SimulationManager
from render_engine import HandView
import json
import pygame

class HandWidget(UIElement):
    def __init__(self, x, y, width, height, hand_view, callback=None, anchor="bottom_center"):
        super().__init__(x, y, width, height, anchor)
        self.hand_view = hand_view
        self.callback = callback # On click
        
    def on_resize(self, parent_w, parent_h):
        # Center bottom of parent
        self.rect.width = parent_w
        self.rect.height = 200 # Fixed height for fan
        
        # Calculate absolute position based on parent
        base_x = self.parent.rect.x if self.parent else 0
        base_y = self.parent.rect.y if self.parent else 0
        
        self.rect.x = base_x
        self.rect.y = base_y + parent_h - 200
        
        # Update internal view
        self.hand_view.rect = self.rect
        self.hand_view.pivot_x = self.rect.centerx
        self.hand_view.pivot_y = self.rect.bottom + self.hand_view.center_y_offset

    def update(self):
        # Sync update
        self.hand_view.update()
        
    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.hand_view.hovered_index != -1:
                # Clicked a card
                if self.callback:
                    self.callback(self.hand_view.hovered_index)
                return True
        return False

    def draw(self, surface, font):
        if not self.visible: return
        self.hand_view.draw(surface)

class EditorView(Panel):
    def __init__(self, x, y, width, height, data_manager, anchor="stretch"):
        super().__init__(x, y, width, height, anchor)
        self.data_manager = data_manager
        self.bg_color = (30, 30, 30)

    def refresh(self):
        pass

class CardEditorView(EditorView):
    def __init__(self, x, y, width, height, data_manager):
        super().__init__(x, y, width, height, data_manager)
        
        # Sidebar for card list
        self.list_panel = Panel(x, y, 200, height, anchor="stretch_vertical")
        self.list_panel.bg_color = (40, 40, 40)
        self.add_child(self.list_panel)
        
        # Content area
        self.content_panel = Panel(x + 200, y, width - 200, height, anchor="stretch")
        self.content_panel.bg_color = (50, 50, 50)
        self.add_child(self.content_panel)
        
        self.current_card_id = None
        self.refresh()

    def refresh(self):
        # Clear existing list buttons
        self.list_panel.children = []
        
        # Calculate offsets based on list_panel position
        lx = self.list_panel.rect.x
        ly = self.list_panel.rect.y
        
        # Add "New Card" button
        btn_new = Button(lx + 10, ly + 10, 180, 30, "+ New Card", self.on_new_card)
        self.list_panel.add_child(btn_new)
        
        # ScrollView for sidebar list
        list_scroll = ScrollView(lx, ly + 50, 200, self.list_panel.rect.height - 50, anchor="stretch_vertical")
        list_scroll.bg_color = (40, 40, 40)
        self.list_panel.add_child(list_scroll)
        
        cy = 0 # Relative y inside scrollview
        for card_id, card_data in self.data_manager.cards.items():
            # Button inside ScrollView needs relative coords (0-based) because ScrollView handles offsetting?
            # Wait, ScrollView child logic in ui_system:
            # "Let's assume child.rect is relative to ScrollView (x=0, y=0 is top-left of content)."
            # So here we use relative 0.
            btn = Button(10, cy, 180, 30, card_data.get("name", card_id), 
                         lambda cid=card_id: self.select_card(cid))
            list_scroll.add_child(btn)
            cy += 35

    def on_new_card(self):
        new_card = self.data_manager.create_default_card()
        import time
        new_card["id"] = f"card.new_{int(time.time())}" 
        self.data_manager.save_item("cards", new_card)
        self.refresh()
        self.select_card(new_card["id"])

    def select_card(self, card_id):
        self.current_card_id = card_id
        self.build_editor_form()

    def build_editor_form(self):
        self.content_panel.children = []
        if not self.current_card_id: return
        
        card = self.data_manager.cards.get(self.current_card_id)
        if not card: return
        
        # Content Panel absolute coords
        cx = self.content_panel.rect.x
        cy = self.content_panel.rect.y
        cw = self.content_panel.rect.width
        ch = self.content_panel.rect.height
        
        # ScrollView for form
        scroll_view = ScrollView(cx, cy, cw, ch, anchor="stretch")
        scroll_view.bg_color = (50, 50, 50)
        self.content_panel.add_child(scroll_view)
        
        # Items inside ScrollView are RELATIVE to its content origin
        y = 20
        x_label = 20
        x_input = 150
        input_w = 300
        
        # ID
        scroll_view.add_child(Label(x_label, y, 100, 20, "ID:"))
        scroll_view.add_child(Label(x_input, y, 300, 20, card["id"]))
        y += 40
        
        # Name
        scroll_view.add_child(Label(x_label, y, 100, 20, "Name:"))
        name_input = TextInput(x_input, y, input_w, 30, card.get("name", ""), 
                               lambda val: self.update_field("name", val))
        scroll_view.add_child(name_input)
        y += 40
        
        # Cost (AP)
        scroll_view.add_child(Label(x_label, y, 100, 20, "Cost (AP):"))
        cost_val = str(card.get("cost", {}).get("ap", 0))
        cost_input = TextInput(x_input, y, 50, 30, cost_val,
                               lambda val: self.update_nested_field("cost", "ap", int(val) if val.isdigit() else 0))
        scroll_view.add_child(cost_input)
        y += 40

        # Target Kind (Dropdown)
        scroll_view.add_child(Label(x_label, y, 100, 20, "Target Kind:"))
        target_kinds = ["enemy", "ally", "self", "all_enemies", "all_allies", "random_enemy"]
        current_kind = card.get("target", {}).get("kind", "enemy")
        try:
            idx = target_kinds.index(current_kind)
        except ValueError:
            target_kinds.append(current_kind)
            idx = len(target_kinds) - 1
            
        dd = Dropdown(x_input, y, 200, 30, target_kinds, idx,
                      lambda val: self.update_nested_field("target", "kind", val))
        scroll_view.add_child(dd)
        y += 40
        
        # Target Count
        scroll_view.add_child(Label(x_label, y, 100, 20, "Target Count:"))
        count_val = str(card.get("target", {}).get("count", 1))
        count_input = TextInput(x_input, y, 50, 30, count_val,
                                lambda val: self.update_nested_field("target", "count", int(val) if val.isdigit() else 1))
        scroll_view.add_child(count_input)
        y += 40
        
        # Tags
        scroll_view.add_child(Label(x_label, y, 100, 20, "Tags:"))
        tags_input = TagInput(x_input, y, input_w, 30, card.get("tags", []),
                              lambda val: self.update_field("tags", val))
        scroll_view.add_child(tags_input)
        y += 50
        
        # Effects Section
        scroll_view.add_child(Label(x_label, y, 200, 25, "EFFECTS"))
        y += 30
        
        effects = card.get("effects", [])
        for i, effect in enumerate(effects):
            # Effect Box - RELATIVE coords inside ScrollView
            box_h = 80
            # Note: Panel usually takes absolute coords. 
            # If we add Panel to ScrollView, ScrollView.draw logic shifts it.
            # But Panel creates a surface/draws rect.
            # The ScrollView logic in ui_system.py:
            # "child.rect.x = self.rect.x + orig_x"
            # So child.rect MUST be relative (orig_x).
            # But Panel constructor takes absolute normally.
            # Here we just pass relative x,y (x_label, y) and it should work 
            # because ScrollView treats them as relative.
            box = Panel(x_label, y, 500, box_h)
            box.bg_color = (60, 60, 70)
            scroll_view.add_child(box)
            
            # Op Dropdown (absolute or relative to Panel?)
            # Panel.draw calls child.draw. It does NOT offset.
            # So children of Panel inside ScrollView need to be relative to ScrollView?
            # Or relative to Panel?
            # If Panel is at (x,y) relative to ScrollView.
            # And Panel.draw is called with offset rect.
            # Panel.draw calls child.draw.
            # Child draw uses child.rect.
            # If child.rect is absolute, it needs to be offset by ScrollView too.
            # BUT ScrollView only iterates its DIRECT children to apply offset.
            # It does NOT recurse into Panel children to apply ScrollView offset.
            # This is a limitation of the simple UI system.
            # FIX: We should NOT use Panel inside ScrollView for layout grouping 
            # unless Panel logic supports propogating offsets or ScrollView recurses.
            # WORKAROUND: Don't use Panel for Effect Box, just draw direct children on ScrollView.
            # Or make Panel transparent/dummy and add children to ScrollView directly.
            # Let's add children to ScrollView directly to be safe, simulating a "box".
            
            # Draw box background? We can't easily without a custom element or Panel.
            # Let's use a Panel but we must manually calculate its children's positions
            # to be relative to ScrollView (NOT Panel) because Panel won't offset them.
            # Wait, if Panel is at (10, 10) relative to ScrollView.
            # And Button is at (20, 20) relative to ScrollView.
            # Then both are direct children of ScrollView?
            # No, if we want them to scroll together...
            
            # Let's simplify: Add everything directly to ScrollView.
            # Draw a background rect? We can add a "RectElement" or just Panel with no children.
            bg_panel = Panel(x_label, y, 500, box_h)
            bg_panel.bg_color = (60, 60, 70)
            scroll_view.add_child(bg_panel)
            
            # Op Dropdown
            ops = ["deal_damage", "gain_guard", "apply_status", "draw", "heal"]
            current_op = effect.get("op", "deal_damage")
            if current_op not in ops: ops.append(current_op)
            
            scroll_view.add_child(Label(x_label + 10, y + 10, 30, 20, "Op:"))
            dd_op = Dropdown(x_label + 50, y + 10, 150, 25, ops, ops.index(current_op),
                             lambda val, idx=i: self.update_effect_op(idx, val))
            scroll_view.add_child(dd_op)
            
            # Args
            scroll_view.add_child(Label(x_label + 210, y + 10, 40, 20, "Args:"))
            args_str = json.dumps(effect.get("args", {}))
            args_input = TextInput(x_label + 260, y + 10, 200, 25, args_str,
                                   lambda val, idx=i: self.update_effect_args_json(idx, val))
            scroll_view.add_child(args_input)
            
            # Remove Button
            btn_rem = Button(x_label + 470, y + 5, 20, 20, "x", lambda idx=i: self.remove_effect(idx))
            btn_rem.bg_color = (100, 50, 50)
            scroll_view.add_child(btn_rem)
            
            y += box_h + 10
            
        # Add Effect Button
        btn_add_fx = Button(x_label, y, 120, 30, "+ Add Effect", self.add_effect)
        scroll_view.add_child(btn_add_fx)
        y += 50

        # Save Button
        save_btn = Button(20, y, 100, 30, "Save Card", self.save_current)
        save_btn.bg_color = (40, 100, 40)
        scroll_view.add_child(save_btn)
        y += 50 # padding at bottom

    def update_field(self, field, value):
        if self.current_card_id:
            self.data_manager.cards[self.current_card_id][field] = value
            
    def update_nested_field(self, parent, child, value):
        if self.current_card_id:
            if parent not in self.data_manager.cards[self.current_card_id]:
                self.data_manager.cards[self.current_card_id][parent] = {}
            self.data_manager.cards[self.current_card_id][parent][child] = value

    def update_effect_op(self, index, new_op):
        if self.current_card_id:
            effects = self.data_manager.cards[self.current_card_id].get("effects", [])
            if 0 <= index < len(effects):
                effects[index]["op"] = new_op
    
    def update_effect_args_json(self, index, json_str):
        if self.current_card_id:
            try:
                new_args = json.loads(json_str)
                effects = self.data_manager.cards[self.current_card_id].get("effects", [])
                if 0 <= index < len(effects):
                    effects[index]["args"] = new_args
            except:
                pass

    def add_effect(self):
        if self.current_card_id:
            if "effects" not in self.data_manager.cards[self.current_card_id]:
                self.data_manager.cards[self.current_card_id]["effects"] = []
            self.data_manager.cards[self.current_card_id]["effects"].append({
                "op": "deal_damage",
                "args": {"amount": 5}
            })
            self.build_editor_form()

    def remove_effect(self, index):
        if self.current_card_id:
            effects = self.data_manager.cards[self.current_card_id].get("effects", [])
            if 0 <= index < len(effects):
                effects.pop(index)
                self.build_editor_form()

    def save_current(self):
        if self.current_card_id:
            self.data_manager.save_item("cards", self.data_manager.cards[self.current_card_id])
            self.refresh()

class LawEditorView(EditorView):
    def __init__(self, x, y, width, height, data_manager):
        super().__init__(x, y, width, height, data_manager)
        self.add_child(Label(x + 20, y + 20, 200, 30, "Law Editor Placeholder"))

class BattleSandboxView(EditorView):
    def __init__(self, x, y, width, height, data_manager):
        super().__init__(x, y, width, height, data_manager)
        
        self.sim = SimulationManager(data_manager)
        self.sim.setup_test_battle()
        
        # Layout - Absolute coords based on x, y
        
        # 1. Top Bar Controls
        top_bar = Panel(x, y, width, 50, anchor="stretch_horizontal")
        top_bar.bg_color = (25, 25, 30)
        self.add_child(top_bar)
        
        # Children of top_bar need absolute coords (Panel doesn't offset)
        btn_restart = Button(x + 10, y + 10, 100, 30, "Restart", self.restart)
        top_bar.add_child(btn_restart)
        
        btn_end_turn = Button(x + 120, y + 10, 100, 30, "End Turn", self.end_turn)
        top_bar.add_child(btn_end_turn)
        
        # 2. Left Log
        self.log_scroll = ScrollView(x, y + 50, 250, height - 350, anchor="stretch_vertical") 
        self.log_scroll.bg_color = (20, 20, 20)
        self.add_child(self.log_scroll)
        
        # 3. Play Area (Center)
        # Enemy
        self.enemy_panel = Panel(x + 260, y + 60, 150, 200)
        self.enemy_panel.bg_color = (60, 30, 30)
        self.add_child(self.enemy_panel)
        
        self.enemy_hp_label = Label(x + 270, y + 70, 100, 20, "HP: ??")
        self.add_child(self.enemy_hp_label) # Add to view directly to avoid panel offset issues if any
        
        # Player Stats (somewhere)
        self.player_stats_panel = Panel(x + 260, y + 300, 150, 100)
        self.player_stats_panel.bg_color = (30, 30, 60)
        self.add_child(self.player_stats_panel)
        self.player_hp_label = Label(x + 270, y + 310, 100, 20, "HP: ??")
        self.player_ap_label = Label(x + 270, y + 340, 100, 20, "AP: ??")
        self.add_child(self.player_hp_label)
        self.add_child(self.player_ap_label)
        
        # 4. Hand View (Bottom)
        hand_view = HandView(x, y + height - 200, width, 200)
        # HandWidget handles its own resizing, but init needs correct x
        self.hand_widget = HandWidget(x, y + height - 200, width, 200, hand_view, self.on_card_clicked)
        self.add_child(self.hand_widget)
        
        self.last_log_count = 0
        self.update_ui()

    def restart(self):
        self.sim = SimulationManager(self.data_manager)
        self.sim.setup_test_battle()
        self.last_log_count = 0
        self.log_scroll.children = []
        self.update_ui()

    def end_turn(self):
        self.sim.pipeline.trigger("end_turn", {})
        self.sim.pipeline.trigger("start_turn", {"entity": "player"}) # Loop back to player for now
        self.update_ui()

    def on_card_clicked(self, index):
        hand = self.sim.state.zones["player"]["hand"]
        if 0 <= index < len(hand):
            card = hand[index]
            # Try to play it
            # Simplified targeting: if needed, target enemy
            # We need to know if it needs a target. Data model says target.kind.
            target = None
            tgt_def = card.get("target", {})
            if tgt_def.get("kind") in ["enemy", "random_enemy"]:
                 target = "enemy"
            
            self.sim.pipeline.trigger("play_card", {
                "card": card,
                "owner": "player",
                "target": target
            })
            self.update_ui()

    def update_ui(self):
        state = self.sim.state
        
        # Update Hand
        player_hand = state.zones["player"]["hand"]
        self.hand_widget.hand_view.set_cards(player_hand)
        
        # Update Stats
        p_stats = state.entities["player"]["stats"]
        self.player_hp_label.text = f"HP: {p_stats['hp']}/{p_stats['max_hp']}"
        self.player_ap_label.text = f"AP: {p_stats['ap']}/{p_stats['max_ap']}"
        
        e_stats = state.entities["enemy"]["stats"]
        self.enemy_hp_label.text = f"Enemy HP: {e_stats['hp']}"
        
        # Update Log
        if len(state.log) > self.last_log_count:
            # Add new logs
            # Relative to log_scroll
            y = len(self.log_scroll.children) * 20
            for i in range(self.last_log_count, len(state.log)):
                msg = state.log[i]
                lbl = Label(5, y, 240, 20, msg)
                self.log_scroll.add_child(lbl)
                y += 20
            self.last_log_count = len(state.log)
            # Auto scroll to bottom?
            self.log_scroll.scroll_y = max(0, self.log_scroll.content_height - self.log_scroll.rect.height)
    
    def update(self):
        super().update()
        # could animate stuff here

class EnemyEditorView(EditorView):
    def __init__(self, x, y, width, height, data_manager):
        super().__init__(x, y, width, height, data_manager)
        self.add_child(Label(x + 20, y + 20, 200, 30, "Enemy Editor Placeholder"))
