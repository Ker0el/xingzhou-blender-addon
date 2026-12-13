# A-星轴

Blender 视口变换小工具：按 `G / R / S` 直接切换到移动 / 旋转 / 缩放工具，用 gizmo 拖拽；可选把 `W` 绑定到框选；带临时开关和 3D 视图 N 面板。

基于 CG Fast Track 的 [Lazy Viewport 1.3](https://github.com/cgfasttrack/lazyviewport) 修改，针对 Blender 5.x 做了兼容和稳定性优化。

## 功能

- `G / R / S`：切换移动 / 旋转 / 缩放工具，然后拖 gizmo
- `Ctrl+Shift+Alt+L`：临时开关；关闭后 `G/R/S` 回到 Blender 原生变换
- 3D 视图按 `N`，在 **A-星轴** 面板里可以：
  - 查看当前状态
  - 临时开启 / 关闭
  - 一键重置为选择工具（清除残留的变换 gizmo）
  - 开关“绑定 W”“快捷键优先”“工具不可用时回退原生变换”
- UV 编辑器保留 Blender 原生 `G/R/S`，不注册会吞掉原生操作的键位
- 选中物体时显示 Blender 原生的移动 gizmo（可在偏好或 N 面板关闭）
- 关闭插件或临时关闭时，会遍历所有已打开窗口，把 3D 视图工具恢复为选择工具，避免 gizmo 残留

## 安装

### 推荐：zip

1. 下载 Release 里的 `xingzhou-1.5.0-blender5.2.zip`
2. Blender：`编辑 > 偏好设置 > 插件`
3. 右上角下拉菜单：`从磁盘安装`
4. 选择 zip，搜索 **A-星轴**，勾选启用

zip 内部结构：

```text
xingzhou/
└── __init__.py
```

### 单文件

也可以直接安装 `xingzhou.py`。文件名必须保持 `xingzhou.py`，改成带横杠或中文的文件名会导致 Python 模块名无效。

如果以前装过旧版 `lazyviewport.py`，请先删除它，避免两份同功能插件同时存在。

## 使用

```text
G / R / S         移动 / 旋转 / 缩放工具
Ctrl+Shift+Alt+L  临时开关
N                 N 侧边栏 → A-星轴 面板
```

原生快捷键（不是本插件注册的）：

```text
Shift + V      边/点滑移
Ctrl + 左键    旋转增量吸附
拖动时按 0     缩放吸附
左键拖动时滚中键  调整比例编辑影响半径
```

## 兼容性

- Blender 4.0 及以上
- 已在 Blender 5.2.3 LTS 实测
- 内部模块名：`xingzhou`

## 与上游 1.3 的差异

1. 适配 Blender 4.0+ 的 `temp_override`，移除旧的 `context.copy` 写法
2. 卸载时完整清理键位，重新启用自动去重，不会叠加快捷键
3. 快捷键置顶，解决 S/R 能用但 G 被 MACHIN3tools 等同键位抢占的问题
4. 去掉 UNDO 标记，切换工具不产生撤销步骤
5. 只切换当前鼠标所在视图的工具，不再强行改动所有 3D 视图
6. 工具不可用时回退原生变换
7. Blender 5.x 的 UV 编辑器不再提供 `builtin.move/rotate/scale`，因此不再注册 UV 键位
8. `W` 改为可选，默认关闭，避免右击选择模式下 W 菜单失效
9. 新增 `Ctrl+Shift+Alt+L` 临时开关
10. 包结构改为 `xingzhou` 包，避免和旧 `lazyviewport.py` 单文件冲突
11. 界面显示名改为 `A-星轴`，便于在插件列表排前
12. 关闭插件时恢复选择工具，避免变换 gizmo 残留
13. 新增 3D 视图 N 面板：状态、临时开关、重置为选择工具、三个偏好开关
14. 新增“选中对象时显示原生移动 gizmo”，使用 Blender 自带的 Object Gizmos → Move，不是自绘坐标轴

## 已知取舍

- 它只是“切换活动工具”，不会像原生 `G` 那样立即进入变换；切换后用鼠标拖 gizmo。
- 原生 `X/Y/Z` 锁轴、`G G` 滑移、90 度旋转快捷键会失效。需要时按 `Ctrl+Shift+Alt+L` 临时关闭，或使用 `Shift+V` 边滑移。
- “快捷键优先”开启时，会覆盖 MACHIN3tools 的 Object Mode `G`（Group）和 Mesh 模式 `R`（Transform Edge Constrained）。可以在 A-星轴 面板里关闭“快捷键优先”，或到键位映射里调整顺序。

## 授权说明

上游 [Lazy Viewport](https://github.com/cgfasttrack/lazyviewport) 仓库没有提供 `LICENSE` 文件。本仓库是个人维护的兼容补丁，未额外声明许可证；公开分发或商用前请先确认原作者授权。上游署名和链接已保留。

## 上游

- 仓库：https://github.com/cgfasttrack/lazyviewport
- Issues：https://github.com/cgfasttrack/lazyviewport/issues
