class_name Deck
extends Pile

## Deck - Player's draw deck with shuffling and draw mechanics

@export var shuffle_on_init: bool = true

func _ready() -> void:
	if shuffle_on_init and not cards.is_empty():
		shuffle()

func initialize_with_card_ids(card_ids: Array[String]) -> void:
	clear()

	for card_id in card_ids:
		var card_data = CardDatabase.get_card_data(card_id)
		if card_data:
			var card_scene = load("res://scenes/card/card.tscn")
			var card = card_scene.instantiate() as Card
			card.initialize(card_data)
			add_card(card)

	if shuffle_on_init:
		shuffle()

func initialize_random(card_count: int) -> void:
	clear()

	var all_card_ids = CardDatabase.get_all_card_ids()
	if all_card_ids.is_empty():
		push_error("Deck: No cards in database to initialize with")
		return

	for i in range(card_count):
		var random_id = all_card_ids[randi() % all_card_ids.size()]
		var card_data = CardDatabase.get_card_data(random_id)

		if card_data:
			var card_scene = load("res://scenes/card/card.tscn")
			var card = card_scene.instantiate() as Card
			card.initialize(card_data)
			add_card(card)

	if shuffle_on_init:
		shuffle()

func get_remaining_count() -> int:
	return get_card_count()
