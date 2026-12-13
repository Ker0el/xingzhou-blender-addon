# Changelog

## 1.5.0 — 2026-12-13

首个 A-星轴 发布版，基于 Lazy Viewport 1.3。

### 修复

- 适配 Blender 4.0+ 的 `temp_override`，移除旧的 `context.copy` 写法
- 卸载时清理键位，重新启用自动去重，不再叠加快捷键
- 快捷键置顶，避免被 MACHIN3tools 等插件的同键位覆盖（上游 issue #3）
- Blender 5.x 的 UV 编辑器不再注册键位，保留原生 `G/R/S`（上游 issue #10）
- `W` 改为可选，默认关闭，避免右击选择模式下 W 菜单失效（上游 issue #11）
- 关闭插件或临时关闭时恢复选择工具，避免变换 gizmo 残留
- 即使从偏好设置窗口取消勾选，也会遍历所有窗口恢复 3D 视图工具

### 新增

- `Ctrl+Shift+Alt+L` 临时开关（上游 issue #13）
- 3D 视图 N 面板：状态、临时开关、重置为选择工具、三个偏好开关
- “绑定 W”“快捷键优先”“工具不可用时回退原生变换”三个偏好
- 工具不可用时自动回退到 Blender 原生变换
- 选中对象时显示 Blender 原生的移动 gizmo（Object Gizmos → Move）

### 变更

- 显示名改为 `A-星轴`，便于在插件列表排前
- 包结构改为 `xingzhou/__init__.py`，避免和旧 `lazyviewport.py` 单文件冲突
- 只切换当前鼠标所在视图的工具，不再强行改动所有 3D 视图
- 去掉 UNDO 标记，切换工具不产生撤销步骤

### 兼容性

- Blender 4.0+
- 实测 Blender 5.2.3 LTS
