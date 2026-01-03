class_name Card
extends Control

## Card - Visual and interactive representation of a card
## Handles rendering, input, drag-and-drop, and animations

enum CardState {
	IN_DECK,
	DRAWING,
	IN_HAND,
	DRAGGING,
	PLAYING,
	IN_PLAY,
	ATTACKING,
	DYING,
	IN_DISCARD
}

# Card data
var card_data: CardData = null
var card_state: CardState = CardState.IN_DECK

# Drag state
var is_draggable: bool = false
var is_being_dragged: bool = false
var is_hovered: bool = false
var drag_offset: Vector2 = Vector2.ZERO
var original_parent: Node = null
var original_index: int = 0

# Target transform (for animations)
var target_position: Vector2 = Vector2.ZERO
var target_rotation: float = 0.0
var target_scale: Vector2 = Vector2.ONE

# Signals
signal card_clicked(card: Card)
signal card_drag_started(card: Card)
signal card_drag_ended(card: Card, drop_position: Vector2)
signal card_hovered(card: Card, hovered: bool)
signal card_selected(card: Card)

# Visual references (will be set when scene is built)
@onready var card_base: Panel = $CardBase
@onready var cost_label: Label = $CardBase/CostLabel
@onready var name_label: Label = $CardBase/NameLabel
@onready var artwork_area: ColorRect = $CardBase/ArtworkArea
@onready var description_label: Label = $CardBase/DescriptionLabel
@onready var stats_container: HBoxContainer = $CardBase/StatsContainer
@onready var attack_label: Label = $CardBase/StatsContainer/AttackLabel
@onready var health_label: Label = $CardBase/StatsContainer/HealthLabel
@onready var hover_highlight: Panel = $HoverHighlight

const CARD_WIDTH = 180
const CARD_HEIGHT = 250

func _ready() -> void:
	# Set card size
	custom_minimum_size = Vector2(CARD_WIDTH, CARD_HEIGHT)
	size = Vector2(CARD_WIDTH, CARD_HEIGHT)

	# Connect mouse signals
	mouse_entered.connect(_on_mouse_entered)
	mouse_exited.connect(_on_mouse_exited)

	# Initialize visual state
	if hover_highlight:
		hover_highlight.visible = false

func initialize(data: CardData) -> void:
	card_data = data
	_update_visuals()

func _update_visuals() -> void:
	if not card_data:
		return

	# Update labels
	if cost_label:
		cost_label.text = str(card_data.mana_cost)

	if name_label:
		name_label.text = card_data.card_name

	if description_label:
		description_label.text = card_data.description

	# Update artwork color
	if artwork_area:
		artwork_area.color = card_data.placeholder_color

	# Update stats (only for minions)
	if stats_container:
		stats_container.visible = card_data.is_minion()

	if attack_label:
		attack_label.text = str(card_data.attack)

	if health_label:
		health_label.text = str(card_data.health)

func set_state(new_state: CardState) -> void:
	card_state = new_state

	match card_state:
		CardState.IN_HAND:
			is_draggable = true
		CardState.IN_PLAY:
			is_draggable = false
		CardState.DRAGGING:
			is_draggable = false
		_:
			is_draggable = false

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed and is_hovered and is_draggable:
				start_drag()
			elif not event.pressed and is_being_dragged:
				end_drag()

	elif event is InputEventMouseMotion and is_being_dragged:
		update_drag_position(get_global_mouse_position())

func start_drag() -> void:
	if not is_draggable:
		return

	is_being_dragged = true
	card_state = CardState.DRAGGING
	drag_offset = get_global_mouse_position() - global_position

	# Store original parent
	original_parent = get_parent()
	if original_parent:
		original_index = get_index()

	# Reparent to drag layer if it exists
	var drag_layer = get_tree().root.get_node_or_null("MainGame/DragPreview")
	if drag_layer:
		var old_global_pos = global_position
		get_parent().remove_child(self)
		drag_layer.add_child(self)
		global_position = old_global_pos

	# Visual feedback
	rotation = 0
	z_index = 1000

	card_drag_started.emit(self)

func update_drag_position(mouse_pos: Vector2) -> void:
	global_position = mouse_pos - drag_offset

func end_drag() -> void:
	if not is_being_dragged:
		return

	is_being_dragged = false
	var drop_position = global_position

	card_drag_ended.emit(self, drop_position)

func return_to_hand() -> void:
	# Return to original parent (hand)
	if original_parent:
		var old_global_pos = global_position
		get_parent().remove_child(self)
		original_parent.add_child(self)
		original_parent.move_child(self, original_index)
		global_position = old_global_pos

	z_index = original_index
	card_state = CardState.IN_HAND
	is_draggable = true

func animate_to_position(pos: Vector2, rot: float = 0.0, duration: float = 0.3) -> void:
	var tween = create_tween()
	tween.set_parallel(true)
	tween.set_ease(Tween.EASE_OUT)
	tween.set_trans(Tween.TRANS_CUBIC)

	tween.tween_property(self, "position", pos, duration)
	tween.tween_property(self, "rotation", rot, duration)

func animate_to_transform(pos: Vector2, rot: float, scl: Vector2, duration: float = 0.3) -> void:
	var tween = create_tween()
	tween.set_parallel(true)
	tween.set_ease(Tween.EASE_OUT)
	tween.set_trans(Tween.TRANS_CUBIC)

	tween.tween_property(self, "position", pos, duration)
	tween.tween_property(self, "rotation", rot, duration)
	tween.tween_property(self, "scale", scl, duration)

func _on_mouse_entered() -> void:
	is_hovered = true
	if hover_highlight:
		hover_highlight.visible = true
	card_hovered.emit(self, true)

func _on_mouse_exited() -> void:
	is_hovered = false
	if hover_highlight:
		hover_highlight.visible = false
	card_hovered.emit(self, false)

func get_card_name() -> String:
	return card_data.card_name if card_data else "Unknown"

func get_card_id() -> String:
	return card_data.card_id if card_data else ""
