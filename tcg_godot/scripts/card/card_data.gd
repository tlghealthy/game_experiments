@tool
class_name CardData
extends Resource

## Card data resource defining all card properties
## This resource can be created and edited in the Godot editor

enum CardType {
	MINION,
	SPELL,
	WEAPON,
	ENCHANTMENT
}

@export var card_id: String = ""
@export var card_name: String = "Card Name"
@export var mana_cost: int = 1
@export_enum("MINION", "SPELL", "WEAPON", "ENCHANTMENT") var card_type: int = CardType.MINION
@export_multiline var description: String = "Card description"

# Minion-specific stats
@export_group("Minion Stats")
@export var attack: int = 1
@export var health: int = 1

# Visual properties
@export_group("Visuals")
@export var placeholder_color: Color = Color.WHITE

func _init(
	p_card_id: String = "",
	p_name: String = "Card",
	p_cost: int = 1,
	p_type: int = CardType.MINION,
	p_attack: int = 1,
	p_health: int = 1,
	p_description: String = "",
	p_color: Color = Color.WHITE
) -> void:
	card_id = p_card_id
	card_name = p_name
	mana_cost = p_cost
	card_type = p_type
	attack = p_attack
	health = p_health
	description = p_description
	placeholder_color = p_color

func is_minion() -> bool:
	return card_type == CardType.MINION

func is_spell() -> bool:
	return card_type == CardType.SPELL

func get_type_name() -> String:
	match card_type:
		CardType.MINION:
			return "Minion"
		CardType.SPELL:
			return "Spell"
		CardType.WEAPON:
			return "Weapon"
		CardType.ENCHANTMENT:
			return "Enchantment"
		_:
			return "Unknown"
