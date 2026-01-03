extends CanvasLayer

## GameUI - Main HUD overlay for the game
## Displays player/opponent stats, turn info, and controls

# UI References
@onready var turn_indicator: Label = $TopBar/TurnIndicator
@onready var opponent_health_label: Label = $TopBar/OpponentInfo/HealthLabel
@onready var opponent_mana_label: Label = $TopBar/OpponentInfo/ManaLabel

@onready var player_health_label: Label = $BottomBar/PlayerInfo/HealthLabel
@onready var player_mana_label: Label = $BottomBar/PlayerInfo/ManaLabel
@onready var end_turn_button: Button = $BottomBar/EndTurnButton

# References to game objects
var player: Player = null
var opponent: Player = null

func _ready() -> void:
	if end_turn_button:
		end_turn_button.pressed.connect(_on_end_turn_pressed)

func initialize(p_player: Player, p_opponent: Player) -> void:
	player = p_player
	opponent = p_opponent

	# Connect to player signals
	if player:
		player.health_changed.connect(_on_player_health_changed)
		player.mana_changed.connect(_on_player_mana_changed)
		player.max_mana_changed.connect(_on_player_mana_changed)

	if opponent:
		opponent.health_changed.connect(_on_opponent_health_changed)
		opponent.mana_changed.connect(_on_opponent_mana_changed)
		opponent.max_mana_changed.connect(_on_opponent_mana_changed)

	# Connect to game manager signals
	GameManager.turn_started.connect(_on_turn_started)

	# Initial update
	_update_all_displays()

func _update_all_displays() -> void:
	_update_player_health()
	_update_player_mana()
	_update_opponent_health()
	_update_opponent_mana()

func _update_player_health() -> void:
	if player and player_health_label:
		player_health_label.text = "HP: %d/%d" % [player.health, player.max_health]

func _update_player_mana() -> void:
	if player and player_mana_label:
		player_mana_label.text = "Mana: %d/%d" % [player.mana, player.max_mana]

func _update_opponent_health() -> void:
	if opponent and opponent_health_label:
		opponent_health_label.text = "HP: %d/%d" % [opponent.health, opponent.max_health]

func _update_opponent_mana() -> void:
	if opponent and opponent_mana_label:
		opponent_mana_label.text = "Mana: %d/%d" % [opponent.mana, opponent.max_mana]

func _on_player_health_changed(_old: int, _new: int) -> void:
	_update_player_health()

func _on_player_mana_changed(_old: int, _new: int) -> void:
	_update_player_mana()

func _on_opponent_health_changed(_old: int, _new: int) -> void:
	_update_opponent_health()

func _on_opponent_mana_changed(_old: int, _new: int) -> void:
	_update_opponent_mana()

func _on_turn_started(active_player: Player) -> void:
	if turn_indicator:
		var is_player_turn = (active_player == player)
		turn_indicator.text = "Turn %d - %s" % [GameManager.turn_number, active_player.player_name]

	# Enable/disable end turn button
	if end_turn_button:
		end_turn_button.disabled = not GameManager.is_player_turn()

func _on_end_turn_pressed() -> void:
	GameManager.end_turn()
