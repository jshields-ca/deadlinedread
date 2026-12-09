class_name RetroUiTheme
extends RefCounted
## Authentic Dark-Mode Midnight/Neon Win98 & Netscape Navigator UI skinning for all modals and HUD bars.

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
			"bar_style": "bar_grad",
			"icon": "res://assets/ui/icon_orbiting.png",
			"bsod": false,
			"wizard_title": true,
			"status": ["56k Ready", "Mid-90s Web", "Hits: 001995"],
		},
		{
			"path": "CanvasLayer/LevelUpOverlay",
			"title": "Setup Wizard - Select Component",
			"bar_style": "bar_grad",
			"icon": "res://assets/ui/icon_evolution.png",
			"bsod": false,
			"divider_before": "UpgradeCardsBox",
			"status": ["Keys 1-3 to pick", "Setup Wizard"],
		},
		{
			"path": "CanvasLayer/PauseOverlay",
			"title": "Control Panel - System Properties",
			"bar_style": "bar_grad",
			"icon": "res://assets/ui/icon_pulse.png",
			"bsod": false,
			"divider_before": "ResumeButton",
			"status": ["Esc to resume", "Control Panel"],
		},
		{
			"path": "CanvasLayer/GameOverOverlay",
			"title": "DEADLINE.EXE - Fatal Exception 0E",
			"bar_style": "bar_bsod",
			"icon": "res://assets/ui/icon_firewall.png",
			"bsod": true,
			"divider_before": "RestartButton",
			"status": ["STOP: 0x0000000E", "DEADLINE.EXE"],
		},
		{
			"path": "CanvasLayer/VictoryOverlay",
			"title": "Setup Complete - Network Saved!",
			"bar_style": "bar_ok",
			"icon": "res://assets/ui/icon_armor.png",
			"bsod": false,
			"divider_before": "ContinueButton",
			"status": ["HTTP 200 OK", "Network Saved"],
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
	title_font: Font,
	hud_bold_font: Font
) -> void:
	var panel: PanelContainer = overlay.get_node_or_null("Center/Panel") as PanelContainer
	var vbox: VBoxContainer = overlay.get_node_or_null("Center/Panel/VBox") as VBoxContainer
	if panel == null or vbox == null:
		return

	var is_bsod: bool = bool(cfg.get("bsod", false))
	panel.add_theme_stylebox_override("panel", _styles["bsod_window" if is_bsod else "window"] as StyleBox)

	if not vbox.has_node("Win98TitleBar"):
		var bar: PanelContainer = _build_title_bar(cfg, title_font, hud_bold_font)
		vbox.add_child(bar)
		vbox.move_child(bar, 0)

	_apply_retro_copy(overlay)

	if bool(cfg.get("wizard_title", false)):
		_build_internet_wizard_layout(vbox, hud_bold_font)
	else:
		var div_target: String = str(cfg.get("divider_before", ""))
		if not div_target.is_empty() and not vbox.has_node("Win98Divider"):
			var anchor_node: Node = vbox.get_node_or_null(div_target)
			if anchor_node != null:
				var div_line: TextureRect = _build_divider()
				div_line.name = "Win98Divider"
				vbox.add_child(div_line)
				vbox.move_child(div_line, anchor_node.get_index())

	if not vbox.has_node("Win98StatusBar"):
		var cells: Array = cfg.get("status", []) as Array
		if not cells.is_empty():
			var sbar: HBoxContainer = _build_status_bar(cells, hud_bold_font)
			sbar.name = "Win98StatusBar"
			vbox.add_child(sbar)

	_skin_buttons_recursive(vbox)


static func _build_internet_wizard_layout(vbox: VBoxContainer, hud_bold_font: Font) -> void:
	if vbox.has_node("Win98WizardCols"):
		return
	vbox.custom_minimum_size = Vector2(360.0, 0.0)

	# Classic Win98 menu bar strip
	var menu_lbl := Label.new()
	menu_lbl.name = "Win98MenuStrip"
	menu_lbl.text = "File   Edit   View   Bookmarks   Help"
	menu_lbl.add_theme_font_size_override("font_size", 10)
	menu_lbl.add_theme_color_override("font_color", Color("#94a3b8"))
	if hud_bold_font != null:
		menu_lbl.add_theme_font_override("font", hud_bold_font)
	vbox.add_child(menu_lbl)
	vbox.move_child(menu_lbl, 1)

	# Netscape Navigator address bar row
	var nav_row := HBoxContainer.new()
	nav_row.name = "NetscapeNavRow"
	nav_row.add_theme_constant_override("separation", 4)
	for glyph in ["<", ">", "R"]:
		var nav_tray := PanelContainer.new()
		nav_tray.add_theme_stylebox_override("panel", _styles["btn_norm"] as StyleBox)
		var g_lbl := Label.new()
		g_lbl.text = glyph
		g_lbl.add_theme_font_size_override("font_size", 9)
		g_lbl.add_theme_color_override("font_color", Color("#cbd5e1"))
		if hud_bold_font != null:
			g_lbl.add_theme_font_override("font", hud_bold_font)
		nav_tray.add_child(g_lbl)
		nav_row.add_child(nav_tray)
	var url_bar: PanelContainer = _build_sunken_cell(
		"Location: http://localhost:1995/prod", Color("#48f5ff"), hud_bold_font
	)
	url_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nav_row.add_child(url_bar)
	vbox.add_child(nav_row)
	vbox.move_child(nav_row, 2)

	# Hide old compact emblem to avoid duplicating the vertical Wizard sidebar
	var old_emblem: Control = vbox.get_node_or_null("Emblem") as Control
	if old_emblem != null:
		old_emblem.visible = false

	# Classic two-column Win95 Internet Wizard body
	var cols := HBoxContainer.new()
	cols.name = "Win98WizardCols"
	cols.add_theme_constant_override("separation", 10)
	vbox.add_child(cols)
	vbox.move_child(cols, 3)

	var sidebar := TextureRect.new()
	sidebar.texture = SpriteCache.get_tex("res://assets/ui/title_sidebar_wizard.png")
	sidebar.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sidebar.custom_minimum_size = Vector2(98.0, 178.0)
	sidebar.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sidebar.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	cols.add_child(sidebar)

	var right_col := VBoxContainer.new()
	right_col.custom_minimum_size = Vector2(246.0, 0.0)
	right_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_col.add_theme_constant_override("separation", 7)
	cols.add_child(right_col)

	var title_lbl: Label = vbox.get_node_or_null("Title") as Label
	if title_lbl != null:
		vbox.remove_child(title_lbl)
		title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		title_lbl.add_theme_font_size_override("font_size", 21)
		title_lbl.add_theme_color_override("font_color", Color("#48f5ff"))
		right_col.add_child(title_lbl)

	var sub_lbl: Label = vbox.get_node_or_null("Subtitle") as Label
	if sub_lbl != null:
		vbox.remove_child(sub_lbl)
		sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		sub_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sub_lbl.text = (
			"Welcome, Web Wizard! Defend the early internet against pop-ups, "
			+ "Y2K & viruses.\n\nMove: WASD / Arrows / Gamepad / Touch.\n"
			+ "Spells auto-cast around you."
		)
		right_col.add_child(sub_lbl)

	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_col.add_child(spacer)
	right_col.add_child(_build_divider())

	var btn_row := HBoxContainer.new()
	btn_row.alignment = BoxContainer.ALIGNMENT_END
	btn_row.add_theme_constant_override("separation", 6)
	right_col.add_child(btn_row)

	var back_btn := Button.new()
	back_btn.text = "< Back"
	back_btn.disabled = true
	back_btn.custom_minimum_size = Vector2(72.0, 32.0)
	back_btn.add_theme_font_size_override("font_size", 11)
	if hud_bold_font != null:
		back_btn.add_theme_font_override("font", hud_bold_font)
	btn_row.add_child(back_btn)

	var start_btn: Button = vbox.get_node_or_null("StartButton") as Button
	if start_btn != null:
		vbox.remove_child(start_btn)
		start_btn.custom_minimum_size = Vector2(124.0, 34.0)
		start_btn.text = "Connect >"
		btn_row.add_child(start_btn)


static func _apply_retro_copy(overlay: Control) -> void:
	var start_btn: Button = overlay.get_node_or_null("Center/Panel/VBox/StartButton") as Button
	if start_btn != null:
		start_btn.text = "Connect >"
	var resume_btn: Button = overlay.get_node_or_null("Center/Panel/VBox/ResumeButton") as Button
	if resume_btn != null:
		resume_btn.text = "Resume Session"
	var restart_btn: Button = overlay.get_node_or_null("Center/Panel/VBox/RestartButton") as Button
	if restart_btn != null:
		restart_btn.text = "Reboot / Retry"
	var go_title: Label = overlay.get_node_or_null("Center/Panel/VBox/Title") as Label
	if overlay.name == "GameOverOverlay" and go_title != null:
		go_title.text = "FATAL EXCEPTION 0E"
	elif overlay.name == "VictoryOverlay" and go_title != null:
		go_title.text = "NETWORK SAVED!"
	var lvp_title: Label = overlay.get_node_or_null("Center/Panel/VBox/Heading") as Label
	if lvp_title != null:
		lvp_title.text = "Select Module to Install"


static func _build_title_bar(cfg: Dictionary, title_font: Font, hud_bold_font: Font) -> PanelContainer:
	var bar := PanelContainer.new()
	bar.name = "Win98TitleBar"
	var style_key: String = str(cfg.get("bar_style", "bar_grad"))
	bar.add_theme_stylebox_override("panel", _styles[style_key] as StyleBox)

	var hbox := HBoxContainer.new()
	hbox.add_theme_constant_override("separation", 5)
	bar.add_child(hbox)

	var icon_path: String = str(cfg.get("icon", ""))
	if not icon_path.is_empty():
		var ico := TextureRect.new()
		ico.texture = SpriteCache.get_tex(icon_path)
		ico.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ico.custom_minimum_size = Vector2(15.0, 15.0)
		ico.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ico.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		hbox.add_child(ico)

	var lbl := Label.new()
	lbl.text = str(cfg.get("title", "Window"))
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lbl.add_theme_font_size_override("font_size", 12)
	lbl.add_theme_color_override("font_color", Color("#f8fafc"))
	lbl.add_theme_color_override("font_shadow_color", Color(0.02, 0.04, 0.09, 0.95))
	lbl.add_theme_constant_override("shadow_offset_x", 1)
	lbl.add_theme_constant_override("shadow_offset_y", 1)
	if title_font != null:
		lbl.add_theme_font_override("font", title_font)
	elif hud_bold_font != null:
		lbl.add_theme_font_override("font", hud_bold_font)
	hbox.add_child(lbl)

	for cap_tex in [
		"res://assets/ui/ui_win98_cap_min.png",
		"res://assets/ui/ui_win98_cap_max.png",
		"res://assets/ui/ui_win98_cap_close.png",
	]:
		var cap := TextureRect.new()
		cap.texture = SpriteCache.get_tex(cap_tex)
		cap.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		cap.custom_minimum_size = Vector2(14.0, 14.0)
		cap.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
		hbox.add_child(cap)

	return bar


static func _build_status_bar(cells: Array, hud_bold_font: Font) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	for idx in range(cells.size()):
		var col := Color("#48f5ff") if idx == 0 else Color("#94a3b8")
		var cell: PanelContainer = _build_sunken_cell(str(cells[idx]), col, hud_bold_font)
		if idx == 0:
			cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(cell)
	return row


static func _build_sunken_cell(text_val: String, text_col: Color, hud_bold_font: Font) -> PanelContainer:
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


static func _build_divider() -> TextureRect:
	var div := TextureRect.new()
	div.texture = SpriteCache.get_tex("res://assets/ui/ui_win98_divider.png")
	div.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	div.custom_minimum_size = Vector2(0.0, 4.0)
	div.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	div.stretch_mode = TextureRect.STRETCH_SCALE
	return div


static func _skin_buttons_recursive(node: Node) -> void:
	for child in node.get_children():
		if child is Button:
			_skin_button(child as Button)
		else:
			_skin_buttons_recursive(child)


static func _skin_button(btn: Button) -> void:
	btn.add_theme_stylebox_override("normal", _styles["btn_norm"] as StyleBox)
	btn.add_theme_stylebox_override("hover", _styles["btn_hover"] as StyleBox)
	btn.add_theme_stylebox_override("focus", _styles["btn_focus"] as StyleBox)
	btn.add_theme_stylebox_override("pressed", _styles["btn_press"] as StyleBox)
	btn.add_theme_stylebox_override("disabled", _styles["btn_press"] as StyleBox)


static func _ensure_styles() -> void:
	if not _styles.is_empty():
		return
	_styles["window"] = _make_9slice("res://assets/ui/ui_win98_window.png", 12.0, 9.0, 4.0)
	_styles["sunken"] = _make_9slice("res://assets/ui/ui_win98_sunken.png", 6.0, 3.0, 4.0)
	_styles["btn_norm"] = _make_9slice("res://assets/ui/ui_win98_button.png", 10.0, 5.0, 4.0)
	_styles["btn_hover"] = _make_9slice("res://assets/ui/ui_win98_button_hover.png", 10.0, 5.0, 4.0)
	_styles["btn_press"] = _make_9slice("res://assets/ui/ui_win98_button_pressed.png", 10.0, 5.0, 4.0)

	var foc: StyleBoxTexture = _make_9slice("res://assets/ui/ui_win98_button_focus.png", 10.0, 5.0, 6.0)
	foc.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	foc.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	_styles["btn_focus"] = foc

	_styles["bar_grad"] = _make_bar_style("res://assets/ui/ui_win98_titlebar_grad.png")
	_styles["bar_bsod"] = _make_bar_style("res://assets/ui/ui_win98_titlebar_bsod.png")
	_styles["bar_ok"] = _make_bar_style("res://assets/ui/ui_win98_titlebar_ok.png")

	var bsod := StyleBoxFlat.new()
	bsod.bg_color = Color("#091959")
	bsod.border_width_left = 2
	bsod.border_width_top = 2
	bsod.border_width_right = 2
	bsod.border_width_bottom = 2
	bsod.border_color = Color("#48f5ff")
	bsod.content_margin_left = 12.0
	bsod.content_margin_right = 12.0
	bsod.content_margin_top = 9.0
	bsod.content_margin_bottom = 9.0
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


static func _make_bar_style(path: String) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = SpriteCache.get_tex(path)
	sb.content_margin_left = 6.0
	sb.content_margin_right = 4.0
	sb.content_margin_top = 3.0
	sb.content_margin_bottom = 3.0
	return sb


static func _make_9slice(path: String, margin_h: float, margin_v: float, tex_m: float) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = SpriteCache.get_tex(path)
	sb.texture_margin_left = tex_m
	sb.texture_margin_top = tex_m
	sb.texture_margin_right = tex_m
	sb.texture_margin_bottom = tex_m
	sb.content_margin_left = margin_h
	sb.content_margin_right = margin_h
	sb.content_margin_top = margin_v
	sb.content_margin_bottom = margin_v
	return sb
