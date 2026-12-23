extends SceneTree
## 截圖：xvfb-run godot --path game -s tests/screenshot.gd -- <輸出.png>


func _initialize() -> void:
	_run()


func _run() -> void:
	var out := "user://shot.png"
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out = args[0]
	var map = load("res://scenes/main.tscn").instantiate()
	root.add_child(map)
	for i in 5:
		await process_frame
	map.select_unit(map.get_node("Units/Lorn"))
	map.hover_cell = Vector2i(7, 4)
	map.queue_redraw()
	for i in 10:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_viewport().get_texture().get_image().save_png(out)
	print("saved ", out)
	quit()
