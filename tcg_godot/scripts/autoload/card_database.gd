extends Node

## CardDatabase - Autoload singleton
## Central repository for all card data in the game
## Loads card resources and provides lookup/instantiation methods

var _card_registry: Dictionary = {}

func _ready() -> void:
	_load_all_cards()

func _load_all_cards() -> void:
	# Load all card resources from the resources/cards directory
	var cards_path = "res://resources/cards/"
	var dir = DirAccess.open(cards_path)

	if dir:
		dir.list_dir_begin()
		var file_name = dir.get_next()

		while file_name != "":
			if file_name.ends_with(".tres"):
				var card_path = cards_path + file_name
				var card_data: CardData = load(card_path)

				if card_data and card_data.card_id != "":
					_card_registry[card_data.card_id] = card_data
					print("Loaded card: ", card_data.card_name, " (ID: ", card_data.card_id, ")")
				else:
					push_warning("Failed to load card or missing ID: " + file_name)

			file_name = dir.get_next()

		dir.list_dir_end()
		print("CardDatabase: Loaded ", _card_registry.size(), " cards")
	else:
		push_error("CardDatabase: Failed to open cards directory")

func get_card_data(card_id: String) -> CardData:
	if _card_registry.has(card_id):
		return _card_registry[card_id]
	else:
		push_warning("CardDatabase: Card ID not found: " + card_id)
		return null

func get_all_card_ids() -> Array:
	return _card_registry.keys()

func get_all_cards() -> Array[CardData]:
	var cards: Array[CardData] = []
	for card_data in _card_registry.values():
		cards.append(card_data)
	return cards

func get_cards_by_type(card_type: CardData.CardType) -> Array[CardData]:
	var filtered_cards: Array[CardData] = []
	for card_data in _card_registry.values():
		if card_data.card_type == card_type:
			filtered_cards.append(card_data)
	return filtered_cards

func get_random_card_data() -> CardData:
	if _card_registry.is_empty():
		return null
	var card_ids = _card_registry.keys()
	var random_id = card_ids[randi() % card_ids.size()]
	return _card_registry[random_id]

func card_exists(card_id: String) -> bool:
	return _card_registry.has(card_id)
