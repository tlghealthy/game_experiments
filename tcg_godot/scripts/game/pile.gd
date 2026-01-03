class_name Pile
extends Node

## Pile - Base class for card collections (deck, discard, etc.)
## Handles basic pile operations: add, remove, shuffle, peek

var cards: Array[Card] = []

signal card_added(card: Card)
signal card_removed(card: Card)
signal shuffled
signal pile_empty

func add_card(card: Card) -> void:
	cards.append(card)
	card_added.emit(card)

func remove_card(card: Card) -> bool:
	var index = cards.find(card)
	if index >= 0:
		cards.remove_at(index)
		card_removed.emit(card)
		if cards.is_empty():
			pile_empty.emit()
		return true
	return false

func draw_top_card() -> Card:
	if cards.is_empty():
		pile_empty.emit()
		return null

	var card = cards.pop_back()
	card_removed.emit(card)

	if cards.is_empty():
		pile_empty.emit()

	return card

func draw_bottom_card() -> Card:
	if cards.is_empty():
		pile_empty.emit()
		return null

	var card = cards.pop_front()
	card_removed.emit(card)

	if cards.is_empty():
		pile_empty.emit()

	return card

func peek_top(count: int = 1) -> Array[Card]:
	var result: Array[Card] = []
	var start_index = max(0, cards.size() - count)

	for i in range(start_index, cards.size()):
		result.append(cards[i])

	return result

func peek_top_card() -> Card:
	if cards.is_empty():
		return null
	return cards[cards.size() - 1]

func shuffle() -> void:
	cards.shuffle()
	shuffled.emit()

func get_card_count() -> int:
	return cards.size()

func is_empty() -> bool:
	return cards.is_empty()

func clear() -> void:
	cards.clear()
	pile_empty.emit()

func get_all_cards() -> Array[Card]:
	return cards.duplicate()

func add_cards(card_array: Array[Card]) -> void:
	for card in card_array:
		add_card(card)
