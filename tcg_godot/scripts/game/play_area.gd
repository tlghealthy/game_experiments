class_name PlayArea
extends Node2D

## PlayArea - Manages cards in play with drop zones
## Handles player and opponent minion placement

@export var max_minions_per_side: int = 7
@export var slot_spacing: float = 200.0
@export var player_zone_y: float = 100.0
@export var opponent_zone_y: float = -100.0

# Card storage
var player_minions: Array[Card] = []
var opponent_minions: Array[Card] = []

# Drop zones (Rect2 for each slot)
var player_drop_zones: Array[Rect2] = []
var opponent_drop_zones: Array[Rect2] = []

# Slot positions
var player_slots: Array[Vector2] = []
var opponent_slots: Array[Vector2] = []

const CARD_WIDTH = 180
const CARD_HEIGHT = 250

signal card_played(card: Card, slot_index: int, is_player: bool)
signal card_removed_from_play(card: Card)
signal play_area_full(is_player: bool)

func _ready() -> void:
	_setup_slots()

func _setup_slots() -> void:
	# Calculate slot positions for player and opponent
	var total_width = (max_minions_per_side - 1) * slot_spacing
	var start_x = -total_width / 2.0

	# Player slots (bottom)
	for i in range(max_minions_per_side):
		var x_pos = start_x + i * slot_spacing
		var slot_pos = Vector2(x_pos, player_zone_y)
		player_slots.append(slot_pos)

		# Create drop zone rect
		var zone_rect = Rect2(
			slot_pos - Vector2(CARD_WIDTH / 2, CARD_HEIGHT / 2),
			Vector2(CARD_WIDTH, CARD_HEIGHT)
		)
		player_drop_zones.append(zone_rect)

	# Opponent slots (top)
	for i in range(max_minions_per_side):
		var x_pos = start_x + i * slot_spacing
		var slot_pos = Vector2(x_pos, opponent_zone_y)
		opponent_slots.append(slot_pos)

		var zone_rect = Rect2(
			slot_pos - Vector2(CARD_WIDTH / 2, CARD_HEIGHT / 2),
			Vector2(CARD_WIDTH, CARD_HEIGHT)
		)
		opponent_drop_zones.append(zone_rect)

func get_drop_zone_at_position(pos: Vector2, is_player: bool = true) -> int:
	var zones = player_drop_zones if is_player else opponent_drop_zones

	for i in range(zones.size()):
		# Convert local position to global
		var global_zone = zones[i]
		global_zone.position += global_position

		if global_zone.has_point(pos):
			# Check if slot is occupied
			var minions = player_minions if is_player else opponent_minions
			if i < minions.size() and minions[i] != null:
				return -1  # Slot occupied
			return i

	return -1  # No valid zone

func add_minion(card: Card, is_player: bool = true, slot_index: int = -1) -> bool:
	var minions = player_minions if is_player else opponent_minions
	var slots = player_slots if is_player else opponent_slots

	# Check if play area is full
	if minions.size() >= max_minions_per_side:
		play_area_full.emit(is_player)
		return false

	# Add card to play area
	if slot_index < 0:
		slot_index = minions.size()

	# Ensure array is large enough
	while minions.size() <= slot_index:
		minions.append(null)

	minions[slot_index] = card
	add_child(card)
	card.set_state(Card.CardState.IN_PLAY)
	card.global_position = slots[slot_index] + global_position

	card_played.emit(card, slot_index, is_player)
	return true

func remove_minion(card: Card) -> void:
	# Remove from player minions
	var index = player_minions.find(card)
	if index >= 0:
		player_minions[index] = null
		remove_child(card)
		card_removed_from_play.emit(card)
		_compact_minions(true)
		return

	# Remove from opponent minions
	index = opponent_minions.find(card)
	if index >= 0:
		opponent_minions[index] = null
		remove_child(card)
		card_removed_from_play.emit(card)
		_compact_minions(false)

func _compact_minions(is_player: bool) -> void:
	# Remove null entries and reposition minions
	var minions = player_minions if is_player else opponent_minions
	var compacted: Array[Card] = []

	for minion in minions:
		if minion != null:
			compacted.append(minion)

	if is_player:
		player_minions = compacted
	else:
		opponent_minions = compacted

	# Reposition remaining minions
	position_minions(is_player)

func position_minions(is_player: bool = true, animated: bool = true) -> void:
	var minions = player_minions if is_player else opponent_minions
	var slots = player_slots if is_player else opponent_slots

	for i in range(minions.size()):
		if minions[i] != null:
			var target_pos = slots[i] + global_position

			if animated:
				CardAnimator.animate_play(minions[i], target_pos, 0.3)
			else:
				minions[i].global_position = target_pos

func get_all_player_minions() -> Array[Card]:
	var result: Array[Card] = []
	for minion in player_minions:
		if minion != null:
			result.append(minion)
	return result

func get_all_opponent_minions() -> Array[Card]:
	var result: Array[Card] = []
	for minion in opponent_minions:
		if minion != null:
			result.append(minion)
	return result

func get_valid_attack_targets(attacker: Card, attacker_is_player: bool) -> Array[Card]:
	# Return enemy minions as valid targets
	if attacker_is_player:
		return get_all_opponent_minions()
	else:
		return get_all_player_minions()

func has_minion(card: Card) -> bool:
	return player_minions.has(card) or opponent_minions.has(card)

func clear_play_area() -> void:
	for minion in player_minions:
		if minion != null:
			remove_child(minion)
			minion.queue_free()

	for minion in opponent_minions:
		if minion != null:
			remove_child(minion)
			minion.queue_free()

	player_minions.clear()
	opponent_minions.clear()
