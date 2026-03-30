# Material Pool Wheel Scroll Design

## Goal

让素材池中的图片在鼠标悬停时支持滚轮上下浏览，不影响当前 RGB 通道拖拽和窗口其它区域交互。

## Scope

- 仅为素材池增加垂直滚轮浏览能力
- 保持现有 `Canvas + Scrollbar + inner Frame` 结构
- 不调整素材池布局、不引入分页或虚拟列表

## Chosen Approach

在 `graytorgb/gui.py` 的素材池 `Canvas` 上绑定鼠标进入/离开事件，进入时注册全局滚轮监听，离开时解除。滚轮事件统一换算成 `Canvas.yview_scroll(...)` 可用的步长，只在素材池内容高度超出可视区域时执行滚动。

## Why This Approach

- 改动面最小，复用现有滚动条和 `Canvas` 滚动区域同步逻辑
- 不影响拖拽数据模型和素材 tile 组件
- 便于将滚轮换算和边界判断拆成纯函数做单元测试

## Risks

- Tk 在不同平台的滚轮事件字段不同，需要兼容 `event.delta` 和 `Button-4/5` 风格
- 使用全局滚轮绑定时必须保证只有鼠标位于素材池内才触发，避免误滚动

## Validation

- 为滚轮步长换算添加单元测试
- 为“是否允许滚动”判断添加单元测试
- 运行相关 `pytest` 用例确认通过
