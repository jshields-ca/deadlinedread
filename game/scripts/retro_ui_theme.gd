class_name RetroUiTheme
extends RefCounted
## Dark-Mode Midnight/Neon Win98 + Netscape UI skinning for all modals, buttons, and HUD bars.

static var _styles: Dictionary = {}


static func apply_to_scene(root: Node, title_font: Font, hud_bold_font: Font) -> void:
	_ensure_styles()

	var xp_bar: ProgressBar = root.get_node_or_null("CanvasLayer/XpProgressBar") as ProgressBar
	if xp_bar != null:
		xp_bar.add_theme_stylebox_override("background", _styles["sunken"] as StyleBox)
		xp_bar.add_theme_stylebox_override("fill", _styles["xp_fill"] as StyleBox)

	var boss_bar: ProgressBar = root.get_node_or_null("CanvasLayer/BossBarMargin/BossVBox/BossHpBar") as ProgressBar
	if boss_bar != null:
		boss_bar.add_theme_stylebox_override("background", _styles["sunken"] as StyleBox)

	var pause_btn: Button = root.get_node_or_null("CanvasLayer/HudMargin/HudVBox/RowTop/PauseButton") as Button
	if pause_btn != null:
		_skin_button(pause_btn)

	var modals: Array[Dictionary] = [
		{
			"path": "CanvasLayer/TitleOverlay",
			"title": "Internet Wizard - Deadline Dread",
			"bar_color": Color("#0b3b6e"),
			"bsod": false,
			"netscape": true,
		},
		{
			"path": "CanvasLayer/LevelUpOverlay",
			"title": "Setup Wizard - Select Component",
			"bar_color": Color("#0b4f5e"),
			"bsod": false,
		},
		{
			"path": "CanvasLayer/PauseOverlay",
			"title": "Control Panel - System Properties",
			"bar_color": Color("#1e3a5f"),
			"bsod": false,
		},
		{
			"path": "CanvasLayer/GameOverOverlay",
			"title": "DEADLINE.EXE - Fatal Exception 0E",
			"bar_color": Color("#7f1d1d"),
			"bsod": true,
		},
		{
			"path": "CanvasLayer/VictoryOverlay",
			"title": "Setup Complete - Prod Deployed!",
			"bar_color": Color("#14532d"),
			"bsod": false,
		},
	]
	for cfg in modals:
		var overlay: Control = root.get_node_or_null(str(cfg["path"])) as Control
		if overlay != null:
			_skin_modal(overlay, cfg, title_font, hud_bold_font)


static func style_upgrade_button(btn: Button, is_evolution: bool) -> void:
	_ensure_styles()
	if is_evolution:
		var evo_norm: StyleBox = _styles["evo_norm"] as StyleBox
		var evo_hover: StyleBox = _styles["evo_hover"] as StyleBox
		btn.add_theme_stylebox_override("normal", evo_norm)
		btn.add_theme_stylebox_override("hover", evo_hover)
		btn.add_theme_stylebox_override("focus", evo_hover)
		btn.add_theme_stylebox_override("pressed", _styles["btn_press"] as StyleBox)
	else:
		_skin_button(btn)


static func _skin_modal(
	overlay: Control,
	cfg: Dictionary,
	_title_font: Font,
	hud_bold_font: Font
) -> void:
	var panel: PanelContainer = overlay.get_node_or_null("Center/Panel") as PanelContainer
	var vbox: VBoxContainer = overlay.get_node_or_null("Center/Panel/VBox") as VBoxContainer
	if panel == null or vbox == null:
		return

	var is_bsod: bool = bool(cfg.get("bsod", false))
	panel.add_theme_stylebox_override("panel", _styles["bsod_window" if is_bsod else "window"] as StyleBox)

	if not vbox.has_node("Win98TitleBar"):
		var bar: PanelContainer = _build_title_bar(
			str(cfg["title"]),
			cfg["bar_color"] as Color,
			hud_bold_font
		)
		vbox.add_child(bar)
		vbox.move_child(bar, 0)

	if bool(cfg.get("netscape", false)) and not vbox.has_node("NetscapeUrlBar"):
		var url_bar: PanelContainer = _build_sunken_bar(
			"Location: http://localhost:1995/prod",
			Color("#48f5ff"),
			hud_bold_font
		)
		url_bar.name = "NetscapeUrlBar"
		vbox.add_child(url_bar)
		vbox.move_child(url_bar, 1)

		var footer := Label.new()
		footer.name = "HitCounterFooter"
		footer.text = "56k Modem Ready  |  Visitors: 001995"
		footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		footer.add_theme_font_size_override("font_size", 10)
		footer.add_theme_color_override("font_color", Color("#64748b"))
		if hud_bold_font != null:
			footer.add_theme_font_override("font", hud_bold_font)
		vbox.add_child(footer)

	_apply_retro_copy(overlay)
	_skin_buttons_recursive(vbox)


static func _apply_retro_copy(overlay: Control) -> void:
	var start_btn: Button = overlay.get_node_or_null("Center/Panel/VBox/StartButton") as Button
	if start_btn != null:
		start_btn.text = "Connect >"
	var restart_btn: Button = overlay.get_node_or_null("Center/Panel/VBox/RestartButton") as Button
	if restart_btn != null:
		restart_btn.text = "Reboot / Retry"
	var go_title: Label = overlay.get_node_or_null("Center/Panel/VBox/Title") as Label
	if overlay.name == "GameOverOverlay" and go_title != null:
		go_title.text = "FATAL EXCEPTION 0E"
	var lvp_title: Label = overlay.get_node_or_null("Center/Panel/VBox/Heading") as Label
	if lvp_title != null:
		lvp_title.text = "Select Module to Install"


static func _build_title_bar(title_text: String, bar_col: Color, hud_bold_font: Font) -> PanelContainer:
	var bar := PanelContainer.new()
	bar.name = "Win98TitleBar"
	var sb := StyleBoxFlat.new()
	sb.bg_color = bar_col
	sb.content_margin_left = 8.0
	sb.content_margin_right = 5.0
	sb.content_margin_top = 3.0
	sb.content_margin_bottom = 3.0
	sb.border_width_bottom = 1
	sb.border_color = Color("#48f5ff")
	bar.add_theme_stylebox_override("panel", sb)

	var hbox := HBoxContainer.new()
	hbox.add_theme_constant_override("separation", 4)
	bar.add_child(hbox)

	var lbl := Label.new()
	lbl.text = title_text
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lbl.add_theme_font_size_override("font_size", 11)
	lbl.add_theme_color_override("font_color", Color("#f8fafc"))
	if hud_bold_font != null:
		lbl.add_theme_font_override("font", hud_bold_font)
	hbox.add_child(lbl)

	for cap in ["?", "X"]:
		var badge := Label.new()
		badge.text = "[%s]" % cap
		badge.add_theme_font_size_override("font_size", 10)
		badge.add_theme_color_override("font_color", Color("#93c5fd"))
		if hud_bold_font != null:
			badge.add_theme_font_override("font", hud_bold_font)
		hbox.add_child(badge)

	return bar


static func _build_sunken_bar(text_val: String, text_col: Color, hud_bold_font: Font) -> PanelContainer:
	var tray := PanelContainer.new()
	tray.add_theme_stylebox_override("panel", _styles["sunken"] as StyleBox)
	var lbl := Label.new()
	lbl.text = text_val
	lbl.add_theme_font_size_override("font_size", 10)
	lbl.add_theme_color_override("font_color", text_col)
	if hud_bold_font != null:
		lbl.add_theme_font_override("font", hud_bold_font)
	tray.add_child(lbl)
	return tray


static func _skin_buttons_recursive(node: Node) -> void:
	for child in node.get_children():
		if child is Button:
			_skin_button(child as Button)
		else:
			_skin_buttons_recursive(child)


static func _skin_button(btn: Button) -> void:
	btn.add_theme_stylebox_override("normal", _styles["btn_norm"] as StyleBox)
	btn.add_theme_stylebox_override("hover", _styles["btn_hover"] as StyleBox)
	btn.add_theme_stylebox_override("focus", _styles["btn_hover"] as StyleBox)
	btn.add_theme_stylebox_override("pressed", _styles["btn_press"] as StyleBox)


static func _ensure_styles() -> void:
	if not _styles.is_empty():
		return
	_styles["window"] = _make_9slice("res://assets/ui/ui_win98_window.png", 14.0, 10.0)
	_styles["sunken"] = _make_9slice("res://assets/ui/ui_win98_sunken.png", 8.0, 4.0)
	_styles["btn_norm"] = _make_9slice("res://assets/ui/ui_win98_button.png", 10.0, 6.0)
	_styles["btn_hover"] = _make_9slice("res://assets/ui/ui_win98_button_hover.png", 10.0, 6.0)
	_styles["btn_press"] = _make_9slice("res://assets/ui/ui_win98_button_pressed.png", 10.0, 6.0)

	var bsod := StyleBoxFlat.new()
	bsod.bg_color = Color("#091959")
	bsod.border_width_left = 2
	bsod.border_width_top = 2
	bsod.border_width_right = 2
	bsod.border_width_bottom = 2
	bsod.border_color = Color("#48f5ff")
	bsod.content_margin_left = 14.0
	bsod.content_margin_right = 14.0
	bsod.content_margin_top = 10.0
	bsod.content_margin_bottom = 10.0
	_styles["bsod_window"] = bsod

	var xp_fill := StyleBoxFlat.new()
	xp_fill.bg_color = Color("#00a8b5")
	_styles["xp_fill"] = xp_fill

	var evo_n := StyleBoxFlat.new()
	evo_n.bg_color = Color("#241b12")
	evo_n.border_width_left = 2
	evo_n.border_width_top = 2
	evo_n.border_width_right = 2
	evo_n.border_width_bottom = 2
	evo_n.border_color = Color("#ffe600")
	evo_n.content_margin_left = 10.0
	evo_n.content_margin_right = 10.0
	evo_n.content_margin_top = 6.0
	evo_n.content_margin_bottom = 6.0
	_styles["evo_norm"] = evo_n

	var evo_h := evo_n.duplicate() as StyleBoxFlat
	evo_h.bg_color = Color("#342817")
	evo_h.border_color = Color("#fff59d")
	_styles["evo_hover"] = evo_h


static func _make_9slice(path: String, margin_h: float, margin_v: float) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = SpriteCache.get_tex(path)
	sb.texture_margin_left = 4.0
	sb.texture_margin_top = 4.0
	sb.texture_margin_right = 4.0
	sb.texture_margin_bottom = 4.0
	sb.content_margin_left = margin_h
	sb.content_margin_right = margin_h
	sb.content_margin_top = margin_v
	sb.content_margin_bottom = margin_v
	return sb
