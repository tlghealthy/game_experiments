extends Node

## CardAnimator - Autoload singleton for card animations
## Centralizes all card animation logic for consistency

signal animation_started(card: Card, animation_type: String)
signal animation_finished(card: Card, animation_type: String)

func create_smooth_tween(node: Node) -> Tween:
	var tween = node.create_tween()
	tween.set_ease(Tween.EASE_OUT)
	tween.set_trans(Tween.TRANS_CUBIC)
	return tween

func animate_draw(card: Card, deck_position: Vector2, target_hand: Hand, duration: float = 0.5) -> void:
	animation_started.emit(card, "draw")

	# Set initial state
	card.global_position = deck_position
	card.scale = Vector2(0.8, 0.8)
	card.rotation = 0
	card.visible = true
	card.set_state(Card.CardState.DRAWING)

	# Add to hand (will calculate target position)
	target_hand.add_card(card, false)

	# Get target transform
	var target_data = target_hand.get_card_target_transform(card)

	# Create animation
	var tween = create_smooth_tween(card)
	tween.set_parallel(true)

	tween.tween_property(card, "position", target_data["position"], duration)
	tween.tween_property(card, "rotation", target_data["rotation"], duration)
	tween.tween_property(card, "scale", target_data["scale"], duration)

	tween.finished.connect(func():
		card.set_state(Card.CardState.IN_HAND)
		target_hand.rearrange_cards(0.2)
		animation_finished.emit(card, "draw")
	)

func animate_play(card: Card, target_position: Vector2, duration: float = 0.5) -> void:
	animation_started.emit(card, "play")

	card.set_state(Card.CardState.PLAYING)

	var tween = create_smooth_tween(card)
	tween.set_parallel(true)

	tween.tween_property(card, "global_position", target_position, duration)
	tween.tween_property(card, "rotation", 0.0, duration)
	tween.tween_property(card, "scale", Vector2.ONE, duration)

	tween.finished.connect(func():
		card.set_state(Card.CardState.IN_PLAY)
		animation_finished.emit(card, "play")
	)

func animate_attack(attacker: Card, target: Node2D, callback: Callable = Callable()) -> void:
	animation_started.emit(attacker, "attack")

	var original_pos = attacker.global_position
	var target_pos = target.global_position

	# Calculate bash position (90% to target)
	var bash_pos = original_pos.lerp(target_pos, 0.9)

	attacker.set_state(Card.CardState.ATTACKING)

	var tween = attacker.create_tween()

	# Move to bash position with scale up
	tween.set_parallel(true)
	tween.set_ease(Tween.EASE_IN)
	tween.set_trans(Tween.TRANS_BACK)

	tween.tween_property(attacker, "global_position", bash_pos, 0.3)
	tween.tween_property(attacker, "scale", Vector2(1.2, 1.2), 0.3)

	# Return to original position
	tween.chain()
	tween.set_parallel(true)
	tween.set_ease(Tween.EASE_OUT)
	tween.set_trans(Tween.TRANS_BACK)

	tween.tween_property(attacker, "global_position", original_pos, 0.3)
	tween.tween_property(attacker, "scale", Vector2.ONE, 0.3)

	# Trigger damage at midpoint
	var damage_timer = attacker.get_tree().create_timer(0.3)
	damage_timer.timeout.connect(func():
		if callback.is_valid():
			callback.call()
	)

	tween.finished.connect(func():
		attacker.set_state(Card.CardState.IN_PLAY)
		animation_finished.emit(attacker, "attack")
	)

func animate_shuffle(pile_visual: Node2D, duration: float = 0.6) -> void:
	var original_pos = pile_visual.position
	var tween = pile_visual.create_tween()

	# Create shake effect
	for i in range(6):
		var offset = Vector2(randf_range(-10, 10), randf_range(-5, 5))
		tween.tween_property(pile_visual, "position", original_pos + offset, 0.05)

	# Return to original position
	tween.tween_property(pile_visual, "position", original_pos, 0.1)

func animate_discard(card: Card, discard_position: Vector2, duration: float = 0.4) -> void:
	animation_started.emit(card, "discard")

	card.set_state(Card.CardState.DYING)

	var tween = create_smooth_tween(card)
	tween.set_parallel(true)

	tween.tween_property(card, "global_position", discard_position, duration)
	tween.tween_property(card, "rotation", 0.0, duration)
	tween.tween_property(card, "scale", Vector2(0.8, 0.8), duration)

	tween.finished.connect(func():
		card.set_state(Card.CardState.IN_DISCARD)
		card.visible = false
		animation_finished.emit(card, "discard")
	)

func animate_damage_flash(node: Node2D, color: Color = Color.RED, duration: float = 0.3) -> void:
	# Visual feedback for taking damage
	if not node.has_node("DamageFlash"):
		var flash = ColorRect.new()
		flash.name = "DamageFlash"
		flash.color = color
		flash.color.a = 0
		flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
		node.add_child(flash)

		if node is Control:
			flash.set_anchors_preset(Control.PRESET_FULL_RECT)
		else:
			flash.size = node.get_rect().size if node.has_method("get_rect") else Vector2(180, 250)

	var flash = node.get_node("DamageFlash")
	var tween = flash.create_tween()

	tween.tween_property(flash, "color:a", 0.5, duration * 0.3)
	tween.tween_property(flash, "color:a", 0.0, duration * 0.7)

	tween.finished.connect(func():
		flash.queue_free()
	)

func animate_heal_pulse(node: Node2D, color: Color = Color.GREEN, duration: float = 0.4) -> void:
	# Visual feedback for healing
	animate_damage_flash(node, color, duration)
