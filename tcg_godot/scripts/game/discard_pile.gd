class_name DiscardPile
extends Pile

## DiscardPile - Stores discarded cards
## Cards can be viewed and potentially retrieved

signal top_card_changed(card: Card)

func add_card(card: Card) -> void:
	super.add_card(card)
	card.set_state(Card.CardState.IN_DISCARD)
	top_card_changed.emit(card)

func get_top_card() -> Card:
	return peek_top_card()

func view_all_cards() -> Array[Card]:
	return get_all_cards()
