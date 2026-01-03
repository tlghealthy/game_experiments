extends Control

## PileViewer - Modal popup to view cards in a pile
## Displays cards in a grid layout

@onready var title_label: Label = $Panel/VBoxContainer/TitleLabel
@onready var card_grid: GridContainer = $Panel/VBoxContainer/ScrollContainer/CardGrid
@onready var close_button: Button = $Panel/VBoxContainer/CloseButton

var displayed_cards: Array[Card] = []

func _ready() -> void:
	visible = false

	if close_button:
		close_button.pressed.connect(_on_close_pressed)

func show_pile(pile: Pile, pile_name: String = "Pile") -> void:
	if not pile:
		return

	# Clear previous cards
	_clear_display()

	# Set title
	if title_label:
		title_label.text = "%s (%d cards)" % [pile_name, pile.get_card_count()]

	# Get all cards from pile
	var cards = pile.get_all_cards()

	# Create visual representations
	for card_data in cards:
		if card_data is Card:
			var card_copy = _create_card_display(card_data.card_data)
			displayed_cards.append(card_copy)
			card_grid.add_child(card_copy)

	visible = true

func _create_card_display(data: CardData) -> Control:
	# Create a simplified card display
	var card_scene = load("res://scenes/card/card.tscn")
	var card = card_scene.instantiate() as Card
	card.initialize(data)
	card.is_draggable = false
	card.custom_minimum_size = Vector2(120, 160)
	card.scale = Vector2(0.67, 0.67)
	return card

func _clear_display() -> void:
	for card in displayed_cards:
		card.queue_free()
	displayed_cards.clear()

	if card_grid:
		for child in card_grid.get_children():
			child.queue_free()

func _on_close_pressed() -> void:
	visible = false
	_clear_display()
