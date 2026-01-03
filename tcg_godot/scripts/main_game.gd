extends Node2D

## MainGame - Main game controller
## Initializes and coordinates all game systems

# Scene references
@onready var player_hand: Hand = $PlayerArea/PlayerHand
@onready var opponent_hand: Hand = $OpponentArea/OpponentHand
@onready var play_area: PlayArea = $PlayArea
@onready var game_ui: CanvasLayer = $GameUI
@onready var pile_viewer: Control = $PileViewer
@onready var drag_preview: CanvasLayer = $DragPreview

# Pile visuals
@onready var player_deck_visual: Control = $PlayerArea/PlayerDeckVisual
@onready var player_discard_visual: Control = $PlayerArea/PlayerDiscardVisual
@onready var opponent_deck_visual: Control = $OpponentArea/OpponentDeckVisual
@onready var opponent_discard_visual: Control = $OpponentArea/OpponentDiscardVisual

# Player references
var player: Player = null
var opponent: Player = null

func _ready() -> void:
	# Create players
	_initialize_players()

	# Set up drag and drop connections
	_setup_drag_and_drop()

	# Initialize game UI
	if game_ui and game_ui.has_method("initialize"):
		game_ui.initialize(player, opponent)

	# Initialize game manager
	GameManager.initialize_game(player, opponent, play_area)

	# Start game after short delay
	await get_tree().create_timer(0.5).timeout
	GameManager.start_game()

func _initialize_players() -> void:
	# Create player
	player = Player.new()
	player.name = "Player"
	player.player_name = "Player"
	player.is_human = true
	add_child(player)

	# Assign hand to player
	player.hand = player_hand

	# Initialize player's deck with random cards
	player.initialize_random_deck(30)

	# Create opponent
	opponent = Player.new()
	opponent.name = "Opponent"
	opponent.player_name = "Opponent"
	opponent.is_human = false
	add_child(opponent)

	# Assign hand to opponent
	opponent.hand = opponent_hand

	# Initialize opponent's deck
	opponent.initialize_random_deck(30)

	print("Players initialized")

func _setup_drag_and_drop() -> void:
	# Connect all cards in player hand to drag signals
	if player_hand:
		player_hand.card_added.connect(_on_card_added_to_hand)

func _on_card_added_to_hand(card: Card) -> void:
	# Connect card drag signals
	if not card.card_drag_ended.is_connected(_on_card_drag_ended):
		card.card_drag_ended.connect(_on_card_drag_ended)

func _on_card_drag_ended(card: Card, drop_position: Vector2) -> void:
	# Check if card was dropped in play area
	var slot_index = play_area.get_drop_zone_at_position(drop_position, true)

	if slot_index >= 0:
		# Valid drop - play the card
		var success = GameManager.play_card_from_hand(card, null)

		if not success:
			# Failed to play (not enough mana, etc.)
			card.return_to_hand()
	else:
		# Invalid drop - return to hand
		card.return_to_hand()

# Pile viewer functions (can be connected to buttons/clicks)
func show_player_discard() -> void:
	if pile_viewer and player and player.discard_pile:
		pile_viewer.show_pile(player.discard_pile, "Your Discard Pile")

func show_opponent_discard() -> void:
	if pile_viewer and opponent and opponent.discard_pile:
		pile_viewer.show_pile(opponent.discard_pile, "Opponent's Discard Pile")

# Combat testing function (for manual testing)
func _input(event: InputEvent) -> void:
	# Press T to test combat
	if event is InputEventKey and event.pressed and event.keycode == KEY_T:
		_test_combat()

func _test_combat() -> void:
	var player_minions = play_area.get_all_player_minions()
	var opponent_minions = play_area.get_all_opponent_minions()

	if player_minions.size() > 0:
		var attacker = player_minions[0]

		if opponent_minions.size() > 0:
			# Attack opponent minion
			GameManager.attack(attacker, opponent_minions[0])
		else:
			# Attack opponent player
			GameManager.attack(attacker, opponent)
