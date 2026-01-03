class_name Player
extends Node

## Player - Represents a player in the game
## Manages health, mana, deck, hand, and discard pile

@export var player_name: String = "Player"
@export var is_human: bool = true
@export var starting_health: int = 30
@export var starting_mana: int = 0
@export var max_mana_cap: int = 10
@export var starting_hand_size: int = 4

# Player state
var health: int = 30
var max_health: int = 30
var mana: int = 0
var max_mana: int = 0
var is_active_player: bool = false

# References to player's piles and hand
var deck: Deck = null
var hand: Hand = null
var discard_pile: DiscardPile = null

# Signals
signal health_changed(old_value: int, new_value: int)
signal mana_changed(old_value: int, new_value: int)
signal max_mana_changed(old_value: int, new_value: int)
signal card_drawn(card: Card)
signal card_played(card: Card)
signal player_died
signal turn_started
signal turn_ended

func _ready() -> void:
	health = starting_health
	max_health = starting_health
	mana = starting_mana
	max_mana = starting_mana

	# Initialize piles
	if not deck:
		deck = Deck.new()
		add_child(deck)

	if not discard_pile:
		discard_pile = DiscardPile.new()
		add_child(discard_pile)

func initialize_deck(card_ids: Array[String]) -> void:
	if deck:
		deck.initialize_with_card_ids(card_ids)

func initialize_random_deck(card_count: int = 30) -> void:
	if deck:
		deck.initialize_random(card_count)

func draw_starting_hand() -> void:
	for i in range(starting_hand_size):
		draw_card()

func draw_card() -> Card:
	if not deck or deck.is_empty():
		push_warning(player_name + ": Cannot draw, deck is empty")
		# TODO: Optionally shuffle discard into deck
		return null

	var card = deck.draw_top_card()
	if card and hand:
		# Animate draw
		var deck_position = deck.global_position if deck.get_parent() else Vector2.ZERO
		CardAnimator.animate_draw(card, deck_position, hand, 0.5)
		card_drawn.emit(card)
		return card

	return null

func can_play_card(card: Card) -> bool:
	if not card or not card.card_data:
		return false

	# Check if player has enough mana
	if card.card_data.mana_cost > mana:
		return false

	# Check if card is in hand
	if hand and not hand.has_card(card):
		return false

	return true

func spend_mana(amount: int) -> bool:
	if amount > mana:
		return false

	var old_mana = mana
	mana -= amount
	mana_changed.emit(old_mana, mana)
	return true

func restore_mana(amount: int) -> void:
	var old_mana = mana
	mana = min(mana + amount, max_mana)
	mana_changed.emit(old_mana, mana)

func take_damage(amount: int) -> void:
	if amount <= 0:
		return

	var old_health = health
	health -= amount
	health = max(0, health)
	health_changed.emit(old_health, health)

	if health <= 0:
		player_died.emit()

func heal(amount: int) -> void:
	if amount <= 0:
		return

	var old_health = health
	health += amount
	health = min(health, max_health)
	health_changed.emit(old_health, health)

func start_turn() -> void:
	is_active_player = true

	# Increase max mana (up to cap)
	if max_mana < max_mana_cap:
		var old_max = max_mana
		max_mana += 1
		max_mana_changed.emit(old_max, max_mana)

	# Restore mana to max
	var old_mana = mana
	mana = max_mana
	mana_changed.emit(old_mana, mana)

	# Draw a card
	draw_card()

	turn_started.emit()

func end_turn() -> void:
	is_active_player = false
	turn_ended.emit()

func get_hand_size() -> int:
	return hand.get_card_count() if hand else 0

func get_deck_size() -> int:
	return deck.get_card_count() if deck else 0

func get_discard_size() -> int:
	return discard_pile.get_card_count() if discard_pile else 0

func is_alive() -> bool:
	return health > 0
