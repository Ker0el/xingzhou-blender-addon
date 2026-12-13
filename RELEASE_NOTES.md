# A-星轴 1.5.0

基于 [Lazy Viewport 1.3](https://github.com/cgfasttrack/lazyviewport) 的 Blender 5.x 兼容优化版。

## 亮点

- `G / R / S` 切换视口移动 / 旋转 / 缩放工具，直接拖 gizmo
- `Ctrl+Shift+Alt+L` 临时开关，关闭后回到 Blender 原生变换
- 3D 视图 N 面板：状态、临时开关、重置为选择工具、三个偏好开关
- UV 编辑器保留原生 `G/R/S`
- 选中对象时显示 Blender 原生的移动 gizmo
- 关闭插件时恢复选择工具，不再残留变换 gizmo
- 快捷键置顶，避免被 MACHIN3tools 等同键位覆盖

## 安装

1. 下载本 Release 的 `xingzhou-1.5.0-blender5.2.zip`
2. Blender：`编辑 > 偏好设置 > 插件 > 从磁盘安装`
3. 搜索 **A-星轴**，勾选启用

## 兼容性

- Blender 4.0+
- 实测 Blender 5.2.3 LTS
- 内部模块名：`xingzhou`

## 说明

上游仓库没有提供 `LICENSE` 文件；本仓库是个人兼容补丁，未额外声明许可证。公开分发或商用前请先确认原作者授权。上游署名和链接已保留。
