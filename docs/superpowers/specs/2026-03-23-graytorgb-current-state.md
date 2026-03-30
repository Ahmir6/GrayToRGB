# GrayToRGB 当前实现总结文档

## 文档目的

本文档用于总结 `GrayToRGB` 当前已经实现的功能、代码结构、关键交互、运行与打包方式，以及后续扩展时应优先阅读的入口。

后续新增功能或修改行为时，优先阅读本文档，而不是回溯历史对话。

对外开源时，建议先从仓库根目录的这些入口开始阅读：

- `README.md`
- `docs/current-state.md`
- `docs/design.md`
- `CHANGELOG.md`

项目实际根目录：

```text
E:\myproject\RGB
```

程序包目录：

```text
E:\myproject\RGB\graytorgb
```

当前仓库已经整理为更适合 GitHub 开源的结构：

- 根目录放项目门面文件（`README`、`LICENSE`、`CHANGELOG`、`requirements`）
- `graytorgb/` 保留源码与打包资源
- `docs/` 提供对外友好的文档入口
- 打包产物 `.exe` 不再建议提交到仓库，应改为通过 GitHub Releases 分发

---

## 当前产品定位

`GrayToRGB` 目前已经不是单一的“三张灰度图合成 RGB”工具，而是一个围绕贴图处理的小型桌面工作台，核心能力包括：

1. 素材池管理
2. 灰度图 RGB 合成
3. 从高度图生成 AO
4. 从彩色 RGB 图拆分出 R/G/B 三张灰度图
5. 深色 / 浅色主题切换
6. 单组预览与保存
7. 批量分组导出

当前主工作流是：

1. 导入图片到素材池
2. 在素材池中右键做处理
3. 将素材池中的图片拖到 `R / G / B` 合成槽位
4. 实时查看预览
5. 保存单张或导出全部分组

---

## 当前已实现功能

### 1. 素材导入

- 支持通过“添加图片”按钮导入
- 支持从系统文件管理器直接拖入素材池
- 支持直接把文件拖入 `R / G / B` 槽位
- 支持格式：
  - `PNG`
  - `JPG / JPEG`
  - `BMP`

说明：

- 导入到素材池时，程序会保留原图通道信息
- 如果后续用于 RGB 合成，实际进入通道合成时会自动按灰度方式使用
- 这样既能支持传统灰度合成，也能支持“彩色图拆分 RGB 通道”

### 2. 素材池

素材池是当前版本的核心中转区。

已支持：

- 缩略图显示
- 选中高亮
- 右键删除素材
- 右键查看本地位置
- 右键保存素材
- 右键快速保存到原目录
- 右键拆分 RGB 通道
- AO 生成结果自动回流素材池
- RGB 拆分结果自动回流素材池
- 素材池中的图片可以直接拖到 `R / G / B` 槽位

右键菜单说明：

- `保存素材`
  - 可对任意素材执行
  - 支持另存为 `PNG / BMP / JPG`
- `快速保存到原目录`
  - 仅对有原始来源目录的素材可用
  - 不弹另存为窗口，直接按素材名保存到原图所在目录
  - AO 结果和 RGB 拆分结果会继承原图目录，因此也可使用此功能
- `拆分 RGB 通道`
  - 仅对彩色图可用
  - 会生成三张灰度素材：`_R`、`_G`、`_B`
- `删除素材`
  - 删除后会同步清理所有分组中引用这张素材的槽位
- `查看本地位置`
  - 仅对来自本地文件的素材可用
  - 对应用内部生成的素材不可用

保存冲突规则：

- 如果目标文件不存在：直接保存
- 如果目标文件已存在：弹窗让用户选择
  - `是`：直接覆盖
  - `否`：自动加序号
  - `取消`：放弃保存

### 3. RGB 合成区

已支持：

- 3 个槽位：`R / G / B`
- 将素材池图片拖入槽位
- 将外部图片直接拖入槽位
- 槽位间拖拽交换
- 右键清空单个槽位
- 三槽位齐全后自动实时预览

合成逻辑：

- 所有输入最终都按灰度图参与合成
- 程序会检查三张图尺寸是否一致
- 尺寸不一致时阻止合成并显示错误提示

### 4. 高度图生成 AO

已支持：

- 在素材池中选中一张图
- 调整参数后点击生成 AO
- AO 图自动加入素材池
- 可直接继续拖入 RGB 合成区
- AO 图会继承原图来源目录，便于快速保存

当前 AO 参数：

- `AO 半径`
- `AO 强度`
- `反转高度方向`

当前 AO 风格：

- 偏“烘焙感”的灰度 AO
- 大面积偏亮
- 凹槽、缝隙、雕刻区域偏暗
- 带柔和过渡

### 5. RGB 彩色图拆分通道

已支持：

- 在素材池中导入一张彩色 RGB 图
- 右键选择 `拆分 RGB 通道`
- 自动生成：
  - `原图名_R.png`
  - `原图名_G.png`
  - `原图名_B.png`
- 三张结果自动加入素材池
- 可直接拖到 RGB 合成区继续使用
- 拆分结果会继承原图来源目录，便于快速保存

这项功能的目的就是减少“导入彩色图 -> 外部软件拆图 -> 再导回程序”的往返操作。

### 6. 批量处理

已支持：

- 一次导入多张图时，按 3 张一组自动切分
- 每组映射为 `R / G / B`
- 支持上一组 / 下一组切换
- 支持导出全部

说明：

- 只有凑满 3 张才会组成完整分组
- 不完整分组不会参与自动批量导出

### 7. 清空功能

已支持三种清空方式：

- `清空 RGB 合成区`
- `清空素材池`
- `全部清空`

行为说明：

- 清空素材池时，会同步把所有分组中的素材引用清掉
- 清空 RGB 合成区时，素材池保留不变

### 8. 主题切换

已支持：

- 界面在 `浅色模式` 和 `深色模式` 之间切换
- 切换入口位于界面右上区域
- 切换时会联动更新：
  - 主背景
  - 卡片区域
  - 标题与正文文字
  - 预览区
  - 素材池卡片
  - 右键菜单

实现目标：

- 深色模式下仍保持文字和边框可读
- 浅色模式下保持原有轻量、清晰的工作流体验

---

## 当前界面结构

主界面分为左右两部分。

左侧：

- RGB 合成区标题
- 分组导航
- `R / G / B` 三个槽位
- 合成预览
- 底部操作按钮

右侧：

- 素材池标题
- 主题切换按钮
- 素材池滚动区
- AO 生成区

当前布局思想：

- 所有素材先进素材池
- 所有处理结果回到素材池
- 素材池是统一入口和统一出口

---

## 关键代码结构

### 1. `main.py`

路径：

[main.py](/e:/myproject/RGB/graytorgb/main.py)

职责：

- 配置运行时环境
- 初始化 `TkinterDnD`
- 启动主界面

### 2. `gui.py`

路径：

[gui.py](/e:/myproject/RGB/graytorgb/gui.py)

职责：

- 主界面布局
- 素材池交互
- 拖拽逻辑
- 分组状态管理
- AO 生成入口
- RGB 拆分入口
- 预览刷新
- 保存与批量导出
- 主题切换与主题样式应用

这是当前最核心的业务文件。

后续只要涉及：

- 新功能按钮
- 素材池交互
- 新的右键菜单
- 新的流程入口
- 拖拽行为
- 主题与界面样式

优先从这里改。

### 3. `image_processor.py`

路径：

[image_processor.py](/e:/myproject/RGB/graytorgb/image_processor.py)

职责：

- 加载图片
- 保留原始素材图
- 转灰度图
- 校验尺寸
- RGB 合成
- 生成缩略图
- 生成 AO
- 拆分 RGB 通道

当前主要函数：

- `load_image(path)`
  - 加载并转为灰度
- `load_asset_image(path)`
  - 加载并保留原始通道
- `validate_dimensions(images)`
- `combine_channels(gray_r, gray_g, gray_b)`
- `create_thumbnail(image, size)`
- `generate_ambient_occlusion(...)`
- `split_rgb_channels(image)`

以后如果新增：

- 法线图生成
- Roughness/Metallic 的辅助处理
- 新的图像滤镜

优先加在这里。

### 4. `drag_drop.py`

路径：

[drag_drop.py](/e:/myproject/RGB/graytorgb/drag_drop.py)

职责：

- 解析外部拖拽进来的文件路径
- 过滤支持格式
- 批量分组切片

主要函数：

- `parse_drop_files(raw_data)`
- `filter_supported_paths(paths)`
- `chunk_paths(paths, group_size=3)`

### 5. `runtime.py`

路径：

[runtime.py](/e:/myproject/RGB/graytorgb/runtime.py)

职责：

- 处理源码运行和打包运行时的 `Tcl/Tk`
- 配置 `tkinterdnd2` 所需的 `tkdnd`
- 兼容当前这台机器上不完整的 `tkinter` 环境

这是打包能否成功启动的关键文件。

后续不要轻易删改这里的运行时路径逻辑，除非明确在修打包问题。

### 6. 测试目录

路径：

[tests](/e:/myproject/RGB/graytorgb/tests)

当前测试覆盖：

- 图像加载
- 灰度转换
- 尺寸校验
- RGB 合成
- AO 生成
- RGB 拆分
- 拖拽路径解析
- 运行时配置

---

## 当前内部数据模型

### `ImageAsset`

定义位置：

[gui.py](/e:/myproject/RGB/graytorgb/gui.py)

字段：

- `asset_id`
- `name`
- `image`
- `source_path`
- `generated`

说明：

- `image` 现在保存的是原始素材图，不一定是灰度图
- `source_path` 用于打开本地位置
- `generated=True` 表示是程序内部生成的结果，例如 AO 或拆分结果

### `groups`

结构：

```python
list[dict[str, str | None]]
```

每组示例：

```python
{
    "R": asset_id_or_none,
    "G": asset_id_or_none,
    "B": asset_id_or_none,
}
```

说明：

- RGB 合成区槽位里不直接存图像对象
- 只存素材池中的 `asset_id`
- 真正渲染和预览时再从 `self.assets` 里取

这样做的好处是：

- 删除素材时能统一清理引用
- 同一张素材可在多个分组复用
- 程序内部生成的素材也能无缝加入流程

---

## 关键交互实现说明

### 1. 素材池拖到 RGB 合成区

当前实现方式：

- 素材池 tile 注册为拖拽源
- 发送 `asset::<asset_id>` 文本数据
- `ChannelSlot` 接收 `DND_Text`
- 如果收到 `asset::...`，就把对应素材放入当前通道

注意：

- 之前这里出过一次 bug
- `tkinterdnd2` 正确事件名是：
  - `<<DragInitCmd>>`
  - `<<DragEndCmd>>`

不是：

- `<<DragInit>>`
- `<<DragEnd>>`

如果以后拖拽再失效，优先先检查这里。

### 2. 通道槽位交换

实现方式：

- 通道槽位自己也可作为拖拽源
- 源槽位只传出自己的通道标识
- 目标槽位收到后交换 `group[source]` 和 `group[target]`

### 3. 从外部拖入文件

实现方式：

- 文件拖到素材池：导入素材池
- 文件拖到 RGB 槽位：
  - 先导入素材池
  - 再把导入结果按当前起始槽位顺序放入 `R/G/B`

### 4. 删除素材

实现方式：

- 从 `assets` 和 `asset_order` 中删除
- 遍历所有 `groups`
- 把所有引用该素材 `asset_id` 的槽位清空
- 刷新素材池和预览

---

## 当前运行与打包方式

### 源码运行

```powershell
python .\graytorgb\main.py
```

### 运行测试

```powershell
python -m pytest .\graytorgb\tests -q -p no:cacheprovider
```

### 编译检查

```powershell
python -m compileall .\graytorgb
```

### 打包

```powershell
pyinstaller --clean .\graytorgb\GrayToRGB.spec
```

当前主交付产物：

GitHub Releases 中的 `GrayToRGB.exe`

仓库本身不再提交 `.exe` 文件，只保留源码与打包配置。

### 当前交付位置

当前建议直接运行：

本地重新打包生成的 `GrayToRGB.exe`

说明：

- 仓库不再内置 exe 成品
- 发布时应通过 GitHub Releases 提供打包版

当前最近一次完整打包产物时间：

```text
2026-03-23 21:04:16
```

---

## 打包运行时注意点

当前 Python 环境本身的 `tkinter` 安装不完整，所以不能只依赖系统环境。

项目里已经内置：

- `runtime_assets/python/tkinter`
- `runtime_assets/tcl`
- `runtime_assets/tkdnd`

并通过：

[runtime.py](/e:/myproject/RGB/graytorgb/runtime.py)

进行启动前修补。

因此：

- 打包日志里即使还看到 `tkinter installation is broken` 警告
- 也不代表最终 exe 一定不能运行

真正判断标准应当是：

1. exe 是否成功生成
2. exe 是否能正常启动

---

## 当前已验证状态

截至本文档生成时，已完成验证：

- `pytest` 通过
- `compileall` 通过
- 打包 exe 启动冒烟通过

最近一次功能完成后，测试数为：

```text
22 passed
```

最近一次完整收尾时还确认过：

- 打包交付文件可成功生成：
  - `GrayToRGB.exe`
- 启动结果：
  - `RUNNING`
- 当前版本包含：
  - 深色 / 浅色主题切换

---

## 后续加功能时的建议入口

### 如果要加新的“素材池右键处理”

优先改：

[gui.py](/e:/myproject/RGB/graytorgb/gui.py)

搜索：

- `AssetTile`
- `_show_context_menu`
- `context_menu`

### 如果要加新的图像算法

优先改：

[image_processor.py](/e:/myproject/RGB/graytorgb/image_processor.py)

并补：

[test_image_processor.py](/e:/myproject/RGB/graytorgb/tests/test_image_processor.py)

### 如果要加新的拖拽行为

优先改：

[gui.py](/e:/myproject/RGB/graytorgb/gui.py)

重点看：

- `ChannelSlot`
- `AssetTile`
- `_on_drop`
- `_on_pool_drop`

### 如果要加新的批量导出规则

优先改：

[gui.py](/e:/myproject/RGB/graytorgb/gui.py)

重点看：

- `_export_all`
- `groups`

### 如果打包后 exe 无法启动

优先检查：

- [runtime.py](/e:/myproject/RGB/graytorgb/runtime.py)
- [GrayToRGB.spec](/e:/myproject/RGB/graytorgb/GrayToRGB.spec)
- `runtime_assets`

如果打包时无法覆盖旧的 `dist/GrayToRGB.exe`：

- 很可能是旧 exe 正在运行或被系统占用
- 可临时改用新的输出目录先出包
- 最终将最新 exe 上传到 GitHub Releases 或单独分享目录

### 当前清理状态

本轮收尾后，已清理：

- 根目录 `GrayToRGB.exe`
- `build`
- 历史发布说明临时文件
- `graytorgb/vendor`
- 测试临时空目录
- 大部分 `__pycache__`

仍可能残留但不影响使用的目录：

- `E:\myproject\RGB\.tmp_pytest`
- `E:\myproject\RGB\pytest-cache-files-0kzk8trv`
- `E:\myproject\RGB\pytest-cache-files-5eaf8rg0`
- `E:\myproject\RGB\pytest-cache-files-v2ht647o`

这些目录是构建残留、权限异常或历史缓存残留，已加入忽略规则，不影响源码仓库与后续发布。

---

## GitHub 开源整理状态

当前源码仓库已经按“更适合 GitHub 开源”的方式做过一轮整理。

### 当前仓库门面文件

根目录已具备这些对外入口：

- `README.md`
- `LICENSE`
- `CHANGELOG.md`
- `requirements.txt`
- `requirements-dev.txt`
- `docs/`

### 当前依赖拆分

- `requirements.txt`
  - 仅保留运行时依赖
  - 当前包括：
    - `Pillow`
    - `tkinterdnd2`
- `requirements-dev.txt`
  - 存放开发与发布依赖
  - 当前包括：
    - `pytest`
    - `pyinstaller`

### 当前发布策略

- GitHub 仓库：仅放源码、文档、配置
- GitHub Releases：放打包后的 `GrayToRGB.exe`
- 不再建议把 `.exe` 直接提交到源码仓库

### 已完成的仓库卫生清理

本轮已确认清理过：

- `.claude`
- `build`
- `dist`
- 根目录历史 `GrayToRGB.exe`
- `graytorgb/vendor`
- 大部分 `__pycache__`
- 测试临时目录

### 当前仍可能看到的非源码残留

以下目录如果仍存在，属于历史权限异常缓存，不属于项目源码：

- `E:\myproject\RGB\.tmp_pytest`
- `E:\myproject\RGB\pytest-cache-files-0kzk8trv`
- `E:\myproject\RGB\pytest-cache-files-5eaf8rg0`
- `E:\myproject\RGB\pytest-cache-files-v2ht647o`

它们已经被忽略，不影响源码仓库提交。

---

## 当前独立发布版

为避免把打包成品与源码仓库混放，当前最新发布版单独存放在源码目录外。

### 独立发布目录

```text
E:\myproject\GrayToRGB_release
```

当前目录内容：

- `GrayToRGB.exe`
- `GrayToRGB_release.zip`
- `README.txt`

说明：

- `GrayToRGB.exe`
  - 当前源码重新打包后的最新成品
- `GrayToRGB_release.zip`
  - 便于直接上传到 GitHub Release 的压缩包
- `README.txt`
  - 简短说明该目录是独立发布目录，不是源码仓库

### 当前推荐发布方式

1. 在 `E:\myproject\RGB` 中维护源码
2. 需要发版时，重新运行：

```powershell
pyinstaller --clean .\graytorgb\GrayToRGB.spec
```

3. 将生成的 exe 拷贝到：

```text
E:\myproject\GrayToRGB_release
```

4. 上传：
   - `GrayToRGB.exe`
   - 或 `GrayToRGB_release.zip`

到 GitHub Releases

### 当前发布版验证状态

最近一次独立发布版已确认：

- `pytest` 通过
- `compileall` 通过
- 独立发布目录中的 exe 启动冒烟通过
- 启动结果：
  - `RUNNING`

---

## 建议的后续增强方向

以下是比较自然的下一步增强点：

1. 一键把拆分出的 `R/G/B` 自动放入合成区
2. 素材池多选删除
3. 素材池搜索或筛选
4. AO 结果命名规则可配置
5. 合成导出文件名可根据素材自动命名
6. 拖拽体验继续打磨
7. 为不同贴图类型增加更多生成器

---

## 结论

当前版本已经形成一个稳定的基础架构：

- 素材统一进素材池
- 图像处理结果统一回素材池
- RGB 合成区只消费素材池中的资产引用

这个结构适合继续扩展，因为以后无论新增：

- AO 变体
- RGB 拆分变体
- 法线图生成
- Roughness/Mask 工具

都可以沿着“素材池处理 -> 回流素材池 -> 拖入合成区”的同一条产品路径继续演进。
