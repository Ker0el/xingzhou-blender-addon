"""A-星轴 1.5.0

G / R / S 切换到 Blender 视口的移动 / 旋转 / 缩放工具，直接拖 gizmo；
可选把 W 绑定到框选工具。也支持在工具不可用的编辑器里回退到原生变换。

Based on Lazy Viewport 1.3 by CG Fast Track
(https://github.com/cgfasttrack/lazyviewport).
Targets Blender 4.0+ (tested on 5.2.3 LTS).
"""

import bpy

bl_info = {
    "name": "A-星轴",
    "author": "CG Fast Track; 星轴 5.x 兼容优化",
    "version": (1, 5, 0),
    "blender": (4, 0, 0),
    "location": "View3D",
    "description": "G/R/S 切换视口移动/旋转/缩放工具，可选 W 框选",
    "category": "Object",
}

addon_keymaps = []  # [(keymap, [keymap_item, ...]), ...]

_TOOL_IDS = (
    ("object.lazy_viewport_move", "G"),
    ("object.lazy_viewport_rotate", "R"),
    ("object.lazy_viewport_scale", "S"),
)
_SELECT_ID = ("object.lazy_viewport_select", "W")
_TOGGLE_ID = "object.lazy_viewport_toggle"
_ALL_IDS = {op_id for op_id, _key in _TOOL_IDS} | {_SELECT_ID[0], _TOGGLE_ID}
_enabled = True
_gizmo_state = {}

# Blender 5.x no longer exposes builtin.move/rotate/scale in the Image Editor.
# Binding the UV Editor there would swallow its native G/R/S, so leave it alone.
_KEYMAP_NAMES = (
    "Object Mode",
    "Mesh",
    "Curve",
    "Lattice",
    "Armature",
    "Metaball",
    "Pose",
)


def _prefs():
    addon = bpy.context.preferences.addons.get(__name__)
    return getattr(addon, "preferences", None) if addon else None


def _opt(name, default):
    prefs = _prefs()
    return getattr(prefs, name) if prefs else default


def _iter_view3d_spaces(context=None):
    """Yield every 3D view space, including inactive workspaces.

    ``bpy.data.screens`` is available even while the Preferences window is
    active, where ``context.screen`` has no 3D view.
    """
    seen = set()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            key = space.as_pointer()
            if key in seen:
                continue
            seen.add(key)
            yield space


def _apply_object_gizmo(prefs, context=None):
    """Show Blender's native Object Gizmos → Move on selected objects."""
    if prefs is None:
        return
    enabled = bool(getattr(prefs, "show_object_gizmo", True))
    for space in _iter_view3d_spaces(context):
        key = space.as_pointer()
        if key not in _gizmo_state:
            _gizmo_state[key] = (
                space.show_gizmo,
                space.show_gizmo_object_translate,
                space.show_gizmo_object_rotate,
                space.show_gizmo_object_scale,
            )
        if enabled:
            space.show_gizmo = True
            space.show_gizmo_object_translate = True
            space.show_gizmo_object_rotate = False
            space.show_gizmo_object_scale = False
        else:
            state = _gizmo_state.get(key)
            if state:
                (
                    space.show_gizmo,
                    space.show_gizmo_object_translate,
                    space.show_gizmo_object_rotate,
                    space.show_gizmo_object_scale,
                ) = state


def _restore_object_gizmo():
    for space in _iter_view3d_spaces():
        state = _gizmo_state.get(space.as_pointer())
        if state:
            (
                space.show_gizmo,
                space.show_gizmo_object_translate,
                space.show_gizmo_object_rotate,
                space.show_gizmo_object_scale,
            ) = state
    _gizmo_state.clear()


def _update_object_gizmo(self, context):
    _apply_object_gizmo(self, context)


def _refresh_keymaps(self, context):
    if not addon_keymaps:
        return
    _unregister_keymaps()
    _register_keymaps()
    if _opt("prioritize", True):
        _prioritize_keymaps()


class LazyViewportPreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    bind_w: bpy.props.BoolProperty(
        name="绑定 W 到框选工具",
        description="关闭后保留 Blender 原生的 W 菜单/行为",
        default=False,
        update=_refresh_keymaps,
    )
    prioritize: bpy.props.BoolProperty(
        name="快捷键优先",
        description="把星轴的键位放到键位表最前，避免被其他插件同键位覆盖",
        default=True,
        update=_refresh_keymaps,
    )
    native_fallback: bpy.props.BoolProperty(
        name="工具不可用时回退原生变换",
        description="当前编辑器没有视口变换工具时，自动调用 Blender 原生 G/R/S",
        default=True,
    )
    show_object_gizmo: bpy.props.BoolProperty(
        name="选中对象时显示原生移动 gizmo",
        description="开启 Blender 自带的 Object Gizmos → Move；选中物体时直接显示原生移动 gizmo",
        default=True,
        update=_update_object_gizmo,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "bind_w")
        layout.prop(self, "prioritize")
        layout.prop(self, "native_fallback")
        layout.separator()
        layout.prop(self, "show_object_gizmo")
        layout.label(text="临时开关：Ctrl+Shift+Alt+L", icon='INFO')
        layout.label(text="修改后立即生效；如未生效请重新启用插件。", icon='INFO')


def _set_tool_in_area(context, area, tool_name):
    space = area.spaces.active
    region = next((r for r in area.regions if r.type == 'WINDOW'), None)
    if region is None:
        return False

    try:
        with context.temp_override(area=area, space_data=space, region=region):
            result = bpy.ops.wm.tool_set_by_id(name=tool_name)
        return 'CANCELLED' not in result
    except (AttributeError, RuntimeError, TypeError):
        return False


def _set_active_tool(context, tool_name):
    """Switch the tool in the editor the key was pressed in.

    Only touching the active area keeps separate viewports independent and
    lets us fall back to native transform in editors without viewport tools.
    """
    area = getattr(context, "area", None)
    if area is not None and area.type in {'VIEW_3D', 'IMAGE_EDITOR'}:
        return _set_tool_in_area(context, area, tool_name)

    screen = getattr(context, "screen", None)
    if screen is None:
        return False

    ok = False
    for area in screen.areas:
        if area.type in {'VIEW_3D', 'IMAGE_EDITOR'}:
            ok = _set_tool_in_area(context, area, tool_name) or ok
    return ok


def _reset_tools(context):
    """Switch visible 3D views back to the Select tool.

    Disabling the add-on removes its shortcuts but does not undo the active
    tool it switched to, which is why the transform gizmo would otherwise
    stay visible. Iterate every window because the user may be disabling the
    add-on from the Preferences window, where ``context.screen`` has no 3D view.
    """
    wm = getattr(context, "window_manager", None) or bpy.context.window_manager
    if wm is None:
        return
    make_override = getattr(context, "temp_override", bpy.context.temp_override)

    for window in wm.windows:
        screen = window.screen
        if screen is None:
            continue
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            region = next((r for r in area.regions if r.type == 'WINDOW'), None)
            if region is None:
                continue
            try:
                with make_override(
                    window=window, area=area, space_data=space, region=region
                ):
                    bpy.ops.wm.tool_set_by_id(name="builtin.select_box")
                area.tag_redraw()
            except (AttributeError, RuntimeError, TypeError):
                pass


def _run_tool(context, tool_name, select=False):
    if _set_active_tool(context, tool_name):
        return {'FINISHED'}

    if not _opt("native_fallback", True):
        return {'CANCELLED'}

    try:
        if select:
            area = getattr(context, "area", None)
            if area is not None and area.type == 'IMAGE_EDITOR':
                bpy.ops.uv.select_box('INVOKE_DEFAULT')
            else:
                bpy.ops.view3d.select_box('INVOKE_DEFAULT')
        else:
            native_op = {
                "builtin.move": bpy.ops.transform.translate,
                "builtin.rotate": bpy.ops.transform.rotate,
                "builtin.scale": bpy.ops.transform.resize,
            }.get(tool_name)
            if native_op is None:
                return {'CANCELLED'}
            native_op('INVOKE_DEFAULT')
    except (RuntimeError, TypeError):
        return {'CANCELLED'}

    return {'FINISHED'}


class LazyViewPortMove(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_move"
    bl_label = "星轴 移动"
    bl_options = {'REGISTER'}

    def execute(self, context):
        return _run_tool(context, "builtin.move")


class LazyViewPortRotate(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_rotate"
    bl_label = "星轴 旋转"
    bl_options = {'REGISTER'}

    def execute(self, context):
        return _run_tool(context, "builtin.rotate")


class LazyViewPortScale(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_scale"
    bl_label = "星轴 缩放"
    bl_options = {'REGISTER'}

    def execute(self, context):
        return _run_tool(context, "builtin.scale")


class LazyViewPortSelect(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_select"
    bl_label = "星轴 框选"
    bl_options = {'REGISTER'}

    def execute(self, context):
        return _run_tool(context, "builtin.select_box", select=True)


class LazyViewPortToggle(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_toggle"
    bl_label = "星轴 临时开关"
    bl_options = {'REGISTER'}

    def execute(self, context):
        global _enabled
        _enabled = not _enabled
        for _km, items in addon_keymaps:
            for item in items:
                if item.idname != _TOGGLE_ID:
                    item.active = _enabled
        if not _enabled:
            _reset_tools(context)
            _restore_object_gizmo()
        else:
            prefs = _prefs()
            if prefs:
                _apply_object_gizmo(prefs, context)
        self.report({'INFO'}, "A-星轴：" + ("开启" if _enabled else "关闭，G/R/S 回到 Blender 原生"))
        return {'FINISHED'}


class LazyViewPortReset(bpy.types.Operator):
    bl_idname = "object.lazy_viewport_reset"
    bl_label = "A-星轴：重置为选择工具"
    bl_options = {'REGISTER'}

    def execute(self, context):
        _reset_tools(context)
        return {'FINISHED'}


class LazyViewPortPanel(bpy.types.Panel):
    bl_idname = "VIEW3D_PT_lazy_viewport"
    bl_label = "A-星轴"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "A-星轴"

    def draw(self, context):
        layout = self.layout
        layout.label(text="状态：" + ("开启" if _enabled else "关闭"))
        layout.operator(
            "object.lazy_viewport_toggle",
            text="临时关闭" if _enabled else "临时开启",
        )
        layout.operator("object.lazy_viewport_reset", text="重置为选择工具")
        prefs = _prefs()
        if prefs:
            layout.separator()
            layout.prop(prefs, "bind_w")
            layout.prop(prefs, "prioritize")
            layout.prop(prefs, "native_fallback")
            layout.separator()
            layout.prop(prefs, "show_object_gizmo")


_CLASSES = (
    LazyViewPortMove,
    LazyViewPortRotate,
    LazyViewPortScale,
    LazyViewPortSelect,
    LazyViewPortToggle,
    LazyViewPortReset,
    LazyViewPortPanel,
)


def _register_keymaps():
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc is None:
        return

    tool_ids = list(_TOOL_IDS)
    if _opt("bind_w", False):
        tool_ids.append(_SELECT_ID)

    for name in _KEYMAP_NAMES:
        km = kc.keymaps.get(name)
        if km is None:
            km = kc.keymaps.new(name=name, space_type='EMPTY')

        # Remove leftovers from an older enable of this add-on.
        for item in list(km.keymap_items):
            if item.idname in _ALL_IDS:
                km.keymap_items.remove(item)

        items = []
        for op_id, key in tool_ids:
            item = km.keymap_items.new(op_id, key, 'PRESS', ctrl=False, shift=False)
            item.active = _enabled
            items.append(item)

        toggle = km.keymap_items.new(
            _TOGGLE_ID, 'L', 'PRESS', ctrl=True, shift=True, alt=True
        )
        items.append(toggle)

        addon_keymaps.append((km, items))


def _prioritize_keymaps():
    """Move our items to the top of each keymap.

    Blender resolves a key event against the first matching item. Other
    add-ons (for example MACHIN3tools binds Group to G in Object Mode) can
    therefore shadow Lazy Viewport if their items were registered first.
    ``new_from_item(..., head=True)`` lets us put ours in front without
    touching the other add-ons' entries.
    """
    for index, (km, items) in enumerate(addon_keymaps):
        try:
            new_items = []
            for item in reversed(items):
                new_item = km.keymap_items.new_from_item(item, head=True)
                km.keymap_items.remove(item)
                new_items.append(new_item)
            addon_keymaps[index] = (km, list(reversed(new_items)))
        except (AttributeError, ReferenceError, RuntimeError):
            # Older Blender without head=True: keep the normal order.
            pass


def _unregister_keymaps():
    for km, items in addon_keymaps:
        for item in items:
            try:
                km.keymap_items.remove(item)
            except (ReferenceError, RuntimeError):
                pass
    addon_keymaps.clear()


def _apply_gizmo_handler(scene, depsgraph):
    try:
        prefs = _prefs()
        if prefs and getattr(prefs, "show_object_gizmo", True):
            _apply_object_gizmo(prefs, bpy.context)
    finally:
        try:
            bpy.app.handlers.depsgraph_update_post.remove(_apply_gizmo_handler)
        except Exception:
            pass


def _restore_gizmo_handler(scene, depsgraph):
    try:
        _restore_object_gizmo()
    finally:
        try:
            bpy.app.handlers.depsgraph_update_post.remove(_restore_gizmo_handler)
        except Exception:
            pass


def register():
    bpy.utils.register_class(LazyViewportPreferences)
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    _register_keymaps()
    if _opt("prioritize", True):
        _prioritize_keymaps()
    # bpy.data is restricted while an add-on registers; apply on the next update.
    try:
        handlers = bpy.app.handlers.depsgraph_update_post
        for fn in (_restore_gizmo_handler, _apply_gizmo_handler):
            if fn in handlers:
                handlers.remove(fn)
        handlers.append(_apply_gizmo_handler)
    except Exception:
        pass


def unregister():
    # Same restriction while unregistering; restore on the next update.
    try:
        handlers = bpy.app.handlers.depsgraph_update_post
        for fn in (_apply_gizmo_handler, _restore_gizmo_handler):
            if fn in handlers:
                handlers.remove(fn)
        handlers.append(_restore_gizmo_handler)
    except Exception:
        pass
    try:
        _reset_tools(bpy.context)
    except Exception:
        pass
    _unregister_keymaps()
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    bpy.utils.unregister_class(LazyViewportPreferences)


if __name__ == "__main__":
    register()
