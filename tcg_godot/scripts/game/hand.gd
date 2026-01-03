class_name Hand
extends Node2D

## Hand - Manages cards in player's hand with fan layout
## Calculates positions and smoothly animates cards into a fan formation

# Hand configuration
@export var max_hand_size: int = 10
@export var fan_radius: float = 800.0
@export var fan_angle_range: float = 35.0  # Total angle spread in degrees
@export var card_overlap: float = 0.6  # 0-1, how much cards overlap
@export var hover_lift_amount: float = 60.0
@export var hover_scale: float = 1.15
@export var max_hand_width: float = 1400.0

# Hand state
var cards: Array[Card] = []
var hand_position: Vector2 = Vector2.ZERO

# Constants
const CARD_WIDTH = 180
const CARD_HEIGHT = 250

signal card_added(card: Card)
signal card_removed(card: Card)
signal hand_full

func _ready() -> void:
	# Hand position will be set by parent or configured
	if hand_position == Vector2.ZERO:
		hand_position = position

func add_card(card: Card, animated: bool = true) -> void:
	if cards.size() >= max_hand_size:
		hand_full.emit()
		return

	# Add card to hand
	add_child(card)
	cards.append(card)
	card.set_state(Card.CardState.IN_HAND)

	# Connect to hover signal
	if not card.card_hovered.is_connected(_on_card_hovered):
		card.card_hovered.connect(_on_card_hovered)

	# Rearrange all cards
	if animated:
		rearrange_cards(0.3)
	else:
		rearrange_cards(0.0)

	card_added.emit(card)

func remove_card(card: Card) -> void:
	var index = cards.find(card)
	if index >= 0:
		cards.remove_at(index)
		card.card_hovered.disconnect(_on_card_hovered)
		remove_child(card)
		rearrange_cards(0.3)
		card_removed.emit(card)

func calculate_card_positions() -> Array[Dictionary]:
	var positions: Array[Dictionary] = []
	var card_count = cards.size()

	if card_count == 0:
		return positions

	# Single card - center it with no rotation
	if card_count == 1:
		positions.append({
			"position": Vector2.ZERO,
			"rotation": 0.0,
			"scale": Vector2.ONE,
			"z_index": 0
		})
		return positions

	# Multiple cards - fan layout
	var angle_step = fan_angle_range / (card_count - 1)
	var start_angle = -fan_angle_range / 2.0

	# Calculate horizontal spread
	var effective_card_width = CARD_WIDTH * card_overlap
	var total_width = min(card_count * effective_card_width, max_hand_width)
	var x_step = total_width / (card_count - 1) if card_count > 1 else 0
	var x_start = -total_width / 2.0

	for i in range(card_count):
		var angle_deg = start_angle + angle_step * i
		var angle_rad = deg_to_rad(angle_deg)

		# Horizontal position
		var x_pos = x_start + x_step * i

		# Calculate Y offset for arc effect
		# Normalize position: -1 to 1
		var normalized_x = (float(i) / (card_count - 1)) * 2.0 - 1.0
		# Parabolic curve for subtle arc
		var arc_factor = 1.0 - (normalized_x * normalized_x * 0.15)
		var y_offset = -fan_radius * (1.0 - arc_factor) * 0.05

		var pos = Vector2(x_pos, y_offset)

		positions.append({
			"position": pos,
			"rotation": angle_rad,
			"scale": Vector2.ONE,
			"z_index": i
		})

	return positions

func rearrange_cards(duration: float = 0.3) -> void:
	var positions = calculate_card_positions()

	for i in range(cards.size()):
		var card = cards[i]
		var target = positions[i]

		# Adjust if card is hovered
		if card.is_hovered and card.card_state == Card.CardState.IN_HAND:
			target["position"].y -= hover_lift_amount
			target["scale"] = Vector2.ONE * hover_scale
			target["z_index"] = 999  # Bring to front

		# Animate to position
		if duration > 0:
			card.animate_to_transform(
				target["position"],
				target["rotation"],
				target["scale"],
				duration
			)
			# Set z_index separately (can't tween it smoothly)
			card.z_index = target["z_index"]
		else:
			card.position = target["position"]
			card.rotation = target["rotation"]
			card.scale = target["scale"]
			card.z_index = target["z_index"]

func _on_card_hovered(card: Card, hovered: bool) -> void:
	# Only react to hover if card is in hand (not being dragged)
	if card.card_state == Card.CardState.IN_HAND:
		rearrange_cards(0.2)

func get_card_count() -> int:
	return cards.size()

func get_card_at_index(index: int) -> Card:
	if index >= 0 and index < cards.size():
		return cards[index]
	return null

func has_card(card: Card) -> bool:
	return cards.has(card)

func clear_hand() -> void:
	for card in cards:
		if card.card_hovered.is_connected(_on_card_hovered):
			card.card_hovered.disconnect(_on_card_hovered)
		remove_child(card)
		card.queue_free()
	cards.clear()

func get_card_target_transform(card: Card) -> Dictionary:
	var index = cards.find(card)
	if index < 0:
		return {"position": Vector2.ZERO, "rotation": 0.0, "scale": Vector2.ONE, "z_index": 0}

	var positions = calculate_card_positions()
	return positions[index]
