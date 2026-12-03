class_name TouchJoystick
extends Control
## Floating touch joystick supporting both Portrait and Landscape Android layouts.

@export var max_radius: float = 48.0
@export var deadzone_ratio: float = 0.15

var output_vector: Vector2 = Vector2.ZERO
var _active_touch_index: int = -1
var _origin: Vector2 = Vector2.ZERO
var _knob_offset: Vector2 = Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		_handle_touch(event as InputEventScreenTouch)
	elif event is InputEventScreenDrag:
		_handle_drag(event as InputEventScreenDrag)


func _handle_touch(event: InputEventScreenTouch) -> void:
	if event.pressed and _active_touch_index == -1:
		_active_touch_index = event.index
		_origin = event.position
		_knob_offset = Vector2.ZERO
		output_vector = Vector2.ZERO
		queue_redraw()
	elif not event.pressed and event.index == _active_touch_index:
		_reset_joystick()


func _handle_drag(event: InputEventScreenDrag) -> void:
	if event.index != _active_touch_index:
		return
	var delta_vec: Vector2 = event.position - _origin
	var clamped_len: float = minf(delta_vec.length(), max_radius)
	var direction: Vector2 = delta_vec.normalized() if delta_vec.length() > 0.001 else Vector2.ZERO
	_knob_offset = direction * clamped_len
	var strength: float = clamped_len / max_radius
	if strength < deadzone_ratio:
		output_vector = Vector2.ZERO
	else:
		var scaled: float = (strength - deadzone_ratio) / (1.0 - deadzone_ratio)
		output_vector = direction * scaled
	queue_redraw()


func reset() -> void:
	_reset_joystick()


func _reset_joystick() -> void:
	_active_touch_index = -1
	_knob_offset = Vector2.ZERO
	output_vector = Vector2.ZERO
	queue_redraw()


func _draw() -> void:
	if _active_touch_index == -1:
		return
	draw_circle(_origin, max_radius, Color(0.0, 0.898, 1.0, 0.14))
	draw_arc(_origin, max_radius, 0.0, TAU, 32, Color(0.0, 0.898, 1.0, 0.55), 2.0)
	draw_circle(_origin + _knob_offset, 18.0, Color(0.0, 0.898, 1.0, 0.72))
