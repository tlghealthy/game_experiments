extends Node

## GameManager - Autoload singleton
## Manages game state, turns, and coordinates game actions

enum GamePhase {
	SETUP,
	MAIN,
	COMBAT,
	END
}

# Game state
var player: Player = null
var opponent: Player = null
var current_player: Player = null
var game_phase: GamePhase = GamePhase.SETUP
var turn_number: int = 0

# References
var play_area: PlayArea = null

# Signals
signal game_started
signal turn_started(active_player: Player)
signal turn_ended(active_player: Player)
signal phase_changed(new_phase: GamePhase)
signal card_played(card: Card, player_who_played: Player)
signal damage_dealt(source: Node, target: Node, amount: int)
signal game_over(winner: Player)

func initialize_game(p_player: Player, p_opponent: Player, p_play_area: PlayArea) -> void:
	player = p_player
	opponent = p_opponent
	play_area = p_play_area

	# Connect player signals
	if player:
		player.player_died.connect(_on_player_died.bind(player))

	if opponent:
		opponent.player_died.connect(_on_player_died.bind(opponent))

func start_game() -> void:
	if not player or not opponent:
		push_error("GameManager: Cannot start game, players not initialized")
		return

	game_phase = GamePhase.SETUP
	turn_number = 0

	# Draw starting hands
	player.draw_starting_hand()
	opponent.draw_starting_hand()

	# Player goes first
	current_player = player
	game_phase = GamePhase.MAIN

	game_started.emit()

	# Start first turn
	await get_tree().create_timer(1.0).timeout
	_start_turn()

func _start_turn() -> void:
	turn_number += 1
	print("Turn ", turn_number, " - ", current_player.player_name)

	current_player.start_turn()
	game_phase = GamePhase.MAIN

	turn_started.emit(current_player)

func end_turn() -> void:
	current_player.end_turn()
	turn_ended.emit(current_player)

	# Switch player
	current_player = opponent if current_player == player else player

	# Start next turn
	await get_tree().create_timer(0.5).timeout
	_start_turn()

func play_card_from_hand(card: Card, target = null) -> bool:
	if not current_player:
		return false

	# Check if player can play the card
	if not current_player.can_play_card(card):
		print("Cannot play card: not enough mana or card not in hand")
		return false

	# Spend mana
	if not current_player.spend_mana(card.card_data.mana_cost):
		return false

	# Remove card from hand
	if current_player.hand:
		current_player.hand.remove_card(card)

	# Play card based on type
	if card.card_data.is_minion():
		_play_minion(card)
	elif card.card_data.is_spell():
		_play_spell(card, target)

	card_played.emit(card, current_player)
	return true

func _play_minion(card: Card) -> void:
	if not play_area:
		return

	var is_player = (current_player == player)
	play_area.add_minion(card, is_player)

func _play_spell(card: Card, target) -> void:
	# Spell logic would go here
	# For now, just discard the spell after playing
	if current_player.discard_pile:
		current_player.discard_pile.add_card(card)

func attack(attacker: Card, target: Node) -> void:
	if not attacker or not target:
		return

	# Determine damage
	var damage = attacker.card_data.attack if attacker.card_data else 0

	# Trigger attack animation
	CardAnimator.animate_attack(attacker, target, func():
		_apply_damage(attacker, target, damage)
	)

func _apply_damage(source: Card, target: Node, amount: int) -> void:
	damage_dealt.emit(source, target, amount)

	# Apply damage to target
	if target is Card:
		# Minion vs Minion
		var target_card = target as Card
		if target_card.card_data:
			target_card.card_data.health -= amount

			# Visual feedback
			CardAnimator.animate_damage_flash(target_card)

			# Check if minion died
			if target_card.card_data.health <= 0:
				_destroy_minion(target_card)

	elif target is Player:
		# Minion vs Player
		var target_player = target as Player
		target_player.take_damage(amount)
		CardAnimator.animate_damage_flash(target_player.get_node("Portrait") if target_player.has_node("Portrait") else target_player)

func _destroy_minion(card: Card) -> void:
	if not play_area:
		return

	# Remove from play area
	play_area.remove_minion(card)

	# Add to discard pile
	var owner_player = _get_card_owner(card)
	if owner_player and owner_player.discard_pile:
		owner_player.discard_pile.add_card(card)
	else:
		card.queue_free()

func _get_card_owner(card: Card) -> Player:
	# Determine which player owns the card
	if play_area.get_all_player_minions().has(card):
		return player
	elif play_area.get_all_opponent_minions().has(card):
		return opponent
	return null

func _on_player_died(dead_player: Player) -> void:
	var winner = opponent if dead_player == player else player
	game_phase = GamePhase.END
	game_over.emit(winner)
	print("Game Over! Winner: ", winner.player_name)

func get_current_player() -> Player:
	return current_player

func is_player_turn() -> bool:
	return current_player == player

func get_game_phase() -> GamePhase:
	return game_phase
