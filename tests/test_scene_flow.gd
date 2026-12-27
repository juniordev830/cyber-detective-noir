extends SceneTree

func _initialize() -> void:
	call_deferred("_test")

func click(scene: Node, point: Vector2, device: int = 0) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.device = device
	event.pressed = true
	event.position = point
	scene._unhandled_input(event)

func touch(scene: Node, point: Vector2) -> void:
	var event := InputEventScreenTouch.new()
	event.pressed = true
	event.position = point
	scene._unhandled_input(event)

func key(scene: Node, code: Key) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	scene._unhandled_input(event)

func _test() -> void:
	change_scene_to_file("res://scenes/main.tscn")
	await process_frame
	await process_frame
	var scene := current_scene
	assert(scene != null)
	assert(scene.evidence == [false, false, false])
	click(scene, Vector2(500, 640))
	assert(not scene.case_closed)
	key(scene, KEY_H)
	assert(scene.notice.contains("camera"))
	click(scene, Vector2(200, 280))
	assert(scene.evidence == [true, false, false])
	click(scene, Vector2(200, 280))
	assert(scene.evidence == [true, false, false])
	# An active investigation must not lose discoveries from one accidental R.
	var detail_before_restart: String = scene.notice
	key(scene, KEY_R)
	await process_frame
	await process_frame
	assert(current_scene == scene and scene.evidence == [true, false, false])
	assert(scene.restart_pending)
	key(scene, KEY_H)
	key(scene, KEY_2)
	touch(scene, Vector2(900, 280))
	assert(scene.evidence == [true, false, false] and scene.notice == detail_before_restart)
	key(scene, KEY_ESCAPE)
	assert(not scene.restart_pending and scene.notice == detail_before_restart)
	# Touch-only restart entry and click cancellation preserve the investigation.
	touch(scene, Vector2(880, 95))
	assert(scene.restart_pending)
	click(scene, Vector2(200, 640))
	assert(not scene.restart_pending and scene.evidence == [true, false, false])
	touch(scene, Vector2(550, 280))
	click(scene, Vector2(900, 280))
	assert(scene.evidence == [true, true, true])
	# Godot can emit a mouse event from the same touch. Cancel must not
	# accidentally accuse the suspect whose region lies below the modal.
	var detail_before_cancel: String = scene.notice
	touch(scene, Vector2(880, 95))
	assert(scene.restart_pending)
	touch(scene, Vector2(200, 640))
	click(scene, Vector2(200, 640), InputEvent.DEVICE_ID_EMULATION)
	assert(not scene.restart_pending and not scene.case_closed)
	assert(scene.notice == detail_before_cancel)
	click(scene, Vector2(200, 640))
	assert(not scene.case_closed)
	touch(scene, Vector2(500, 640))
	assert(scene.case_closed)
	var notice: String = scene.notice
	key(scene, KEY_H)
	assert(scene.notice == notice)
	key(scene, KEY_R)
	await process_frame
	await process_frame
	assert(current_scene != null and not current_scene.case_closed)
	assert(current_scene.evidence == [false, false, false])
	# Keyboard-only route, including rereading evidence and gated accusations.
	scene = current_scene
	key(scene, KEY_5)
	assert(scene.evidence == [false, false, false] and not scene.case_closed)
	key(scene, KEY_1)
	assert(scene.evidence == [true, false, false])
	var first_detail: String = scene.notice
	key(scene, KEY_2)
	assert(scene.evidence == [true, true, false])
	key(scene, KEY_1)
	assert(scene.notice == first_detail)
	touch(scene, Vector2(1070, 95))
	assert(scene.notice.contains("porta"))
	key(scene, KEY_3)
	assert(scene.evidence == [true, true, true])
	key(scene, KEY_4)
	assert(not scene.case_closed)
	key(scene, KEY_5)
	assert(scene.case_closed)
	touch(scene, Vector2(900, 640))
	await process_frame
	await process_frame
	assert(current_scene != null and not current_scene.case_closed)
	assert(current_scene.evidence == [false, false, false])
	# Confirming a restart is explicit and works both with keyboard and touch.
	scene = current_scene
	key(scene, KEY_1)
	key(scene, KEY_R)
	key(scene, KEY_R) # Opening or repeating R must never confirm.
	assert(scene.restart_pending and scene.evidence == [true, false, false])
	key(scene, KEY_ENTER)
	await process_frame
	await process_frame
	assert(current_scene != null and current_scene.evidence == [false, false, false])
	assert(not current_scene.restart_pending)
	scene = current_scene
	touch(scene, Vector2(200, 280))
	touch(scene, Vector2(880, 95))
	assert(scene.restart_pending and scene.evidence == [true, false, false])
	touch(scene, Vector2(900, 640))
	await process_frame
	await process_frame
	assert(current_scene != null and current_scene.evidence == [false, false, false])
	assert(not current_scene.restart_pending)
	print("Scene flow: 37 assertions passed")
	quit()
