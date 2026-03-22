# GrayToRGB 实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 构建一个 Windows 11 桌面工具，将三张灰度图分别映射到 R、G、B 通道，合成一张彩色图片。

**架构：** 采用模块化设计，分离图像处理逻辑与界面逻辑。使用 tkinterdnd2 实现拖拽功能，Pillow 处理图像通道合成。

**技术栈：** Python 3 + Tkinter + tkinterdnd2 + Pillow + pytest

---

## 文件结构

```
graytorgb/
├── main.py                 # 程序入口，创建主窗口
├── gui.py                  # 界面布局、控件、事件处理
├── image_processor.py      # 图像处理核心：加载、转换、合成
├── requirements.txt        # 依赖声明
└── tests/
    ├── __init__.py
    ├── test_image_processor.py  # 图像处理单元测试
    └── fixtures/                 # 测试图片
        ├── test_r.png
        ├── test_g.png
        ├── test_b.png
        └── test_color.png
```

### 模块职责

| 模块 | 职责 |
|------|------|
| `main.py` | 程序入口，初始化 TkinterDnD，创建应用窗口 |
| `gui.py` | 界面布局（槽位、预览区、按钮）、拖拽事件绑定、状态管理 |
| `image_processor.py` | 图片加载、灰度转换、尺寸校验、通道合成、缩略图生成 |

---

## 任务分解

---

### 任务 1：项目初始化

**文件：**
- 创建：`graytorgb/requirements.txt`
- 创建：`graytorgb/tests/__init__.py`

- [ ] **步骤 1：创建项目目录结构**

```bash
mkdir -p graytorgb/tests/fixtures
```

- [ ] **步骤 2：创建 requirements.txt**

```txt
Pillow>=10.0.0
tkinterdnd2>=0.3.0
pytest>=8.0.0
```

- [ ] **步骤 3：创建 tests/__init__.py**

```python
# 测试包初始化
```

- [ ] **步骤 4：安装依赖**

```bash
pip install -r graytorgb/requirements.txt
```

- [ ] **步骤 5：Commit**

```bash
git add graytorgb/
git commit -m "chore: 初始化项目结构和依赖"
```

---

### 任务 2：图像处理核心 - 图片加载与灰度转换

**文件：**
- 创建：`graytorgb/image_processor.py`
- 创建：`graytorgb/tests/test_image_processor.py`
- 创建：`graytorgb/tests/fixtures/test_color.png`（彩色测试图）
- 创建：`graytorgb/tests/fixtures/test_r.png`（灰度测试图）

- [ ] **步骤 1：创建测试图片（使用 Pillow 生成）**

在 Python 中运行：

```python
from PIL import Image

# 创建彩色测试图（红、绿、蓝三色块）
color_img = Image.new('RGB', (100, 100), color='red')
color_img.save('graytorgb/tests/fixtures/test_color.png')

# 创建灰度测试图
gray_img = Image.new('L', (100, 100), color=128)
gray_img.save('graytorgb/tests/fixtures/test_r.png')
gray_img.save('graytorgb/tests/fixtures/test_g.png')
gray_img.save('graytorgb/tests/fixtures/test_b.png')
```

- [ ] **步骤 2：编写失败的测试 - 加载图片**

```python
# graytorgb/tests/test_image_processor.py
import os
from PIL import Image
from image_processor import load_image

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), 'fixtures')

def test_load_image_png():
    """测试加载 PNG 图片"""
    path = os.path.join(FIXTURES_DIR, 'test_r.png')
    img = load_image(path)
    assert img is not None
    assert img.mode == 'L'  # 灰度模式
    assert img.size == (100, 100)

def test_load_image_nonexistent():
    """测试加载不存在的文件"""
    img = load_image('/nonexistent/path.png')
    assert img is None
```

- [ ] **步骤 3：运行测试验证失败**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py -v
```

预期：FAIL，报错 "ModuleNotFoundError: No module named 'image_processor'"

- [ ] **步骤 4：实现 load_image 函数**

```python
# graytorgb/image_processor.py
from PIL import Image
from typing import Optional

SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.bmp'}

def load_image(path: str) -> Optional[Image.Image]:
    """
    加载图片文件，自动转换为灰度

    Args:
        path: 图片文件路径

    Returns:
        PIL Image（灰度模式）或 None（加载失败）
    """
    try:
        img = Image.open(path)
        # 转换为灰度
        if img.mode != 'L':
            img = img.convert('L')
        return img
    except Exception:
        return None
```

- [ ] **步骤 5：运行测试验证通过**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_load_image_png -v
```

预期：PASS

- [ ] **步骤 6：编写失败的测试 - 彩色图片自动转灰度**

```python
# graytorgb/tests/test_image_processor.py (追加)

def test_load_image_color_to_grayscale():
    """测试彩色图片自动转为灰度"""
    path = os.path.join(FIXTURES_DIR, 'test_color.png')
    img = load_image(path)
    assert img is not None
    assert img.mode == 'L'  # 应转换为灰度
```

- [ ] **步骤 7：运行测试验证通过**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_load_image_color_to_grayscale -v
```

预期：PASS（已在步骤 4 实现）

- [ ] **步骤 8：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现图片加载和灰度转换功能"
```

---

### 任务 3：图像处理核心 - 尺寸校验

**文件：**
- 修改：`graytorgb/image_processor.py`
- 修改：`graytorgb/tests/test_image_processor.py`

- [ ] **步骤 1：编写失败的测试 - 尺寸校验**

```python
# graytorgb/tests/test_image_processor.py (追加)
from image_processor import validate_dimensions

def test_validate_dimensions_same_size():
    """测试相同尺寸图片通过校验"""
    img1 = Image.new('L', (100, 100))
    img2 = Image.new('L', (100, 100))
    img3 = Image.new('L', (100, 100))

    is_valid, error = validate_dimensions([img1, img2, img3])
    assert is_valid is True
    assert error is None

def test_validate_dimensions_different_size():
    """测试不同尺寸图片校验失败"""
    img1 = Image.new('L', (100, 100))
    img2 = Image.new('L', (200, 200))
    img3 = Image.new('L', (100, 100))

    is_valid, error = validate_dimensions([img1, img2, img3])
    assert is_valid is False
    assert "尺寸不一致" in error

def test_validate_dimensions_single_image():
    """测试单张图片总是通过"""
    img = Image.new('L', (100, 100))

    is_valid, error = validate_dimensions([img])
    assert is_valid is True
    assert error is None
```

- [ ] **步骤 2：运行测试验证失败**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_validate_dimensions_same_size -v
```

预期：FAIL，报错 "cannot import name 'validate_dimensions'"

- [ ] **步骤 3：实现 validate_dimensions 函数**

```python
# graytorgb/image_processor.py (追加)
from typing import List, Tuple

def validate_dimensions(images: List[Image.Image]) -> Tuple[bool, Optional[str]]:
    """
    校验所有图片尺寸是否一致

    Args:
        images: PIL Image 列表

    Returns:
        tuple: (is_valid, error_message)
    """
    if len(images) < 2:
        return True, None

    first_size = images[0].size
    for i, img in enumerate(images[1:], 1):
        if img.size != first_size:
            return False, f"图片尺寸不一致：图片1={first_size}，图片{i+1}={img.size}"

    return True, None
```

- [ ] **步骤 4：运行测试验证通过**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py -k validate_dimensions -v
```

预期：全部 PASS

- [ ] **步骤 5：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现图片尺寸校验功能"
```

---

### 任务 4：图像处理核心 - 通道合成

**文件：**
- 修改：`graytorgb/image_processor.py`
- 修改：`graytorgb/tests/test_image_processor.py`

- [ ] **步骤 1：编写失败的测试 - 通道合成**

```python
# graytorgb/tests/test_image_processor.py (追加)
from image_processor import combine_channels

def test_combine_channels_success():
    """测试成功合成三通道"""
    # 创建不同亮度的灰度图
    r = Image.new('L', (50, 50), color=255)  # 红通道最亮
    g = Image.new('L', (50, 50), color=128)  # 绿通道中等
    b = Image.new('L', (50, 50), color=0)    # 蓝通道最暗

    result = combine_channels(r, g, b)

    assert result.mode == 'RGB'
    assert result.size == (50, 50)
    # 检查左上角像素
    pixel = result.getpixel((0, 0))
    assert pixel == (255, 128, 0)

def test_combine_channels_size_mismatch():
    """测试尺寸不一致时报错"""
    r = Image.new('L', (50, 50))
    g = Image.new('L', (100, 100))  # 尺寸不同
    b = Image.new('L', (50, 50))

    try:
        combine_channels(r, g, b)
        assert False, "应该抛出异常"
    except ValueError as e:
        assert "尺寸不一致" in str(e)
```

- [ ] **步骤 2：运行测试验证失败**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_combine_channels_success -v
```

预期：FAIL，报错 "cannot import name 'combine_channels'"

- [ ] **步骤 3：实现 combine_channels 函数**

```python
# graytorgb/image_processor.py (追加)

def combine_channels(gray_r: Image.Image, gray_g: Image.Image, gray_b: Image.Image) -> Image.Image:
    """
    将三张灰度图合成为 RGB 图片

    Args:
        gray_r: PIL Image，作为 R 通道
        gray_g: PIL Image，作为 G 通道
        gray_b: PIL Image，作为 B 通道

    Returns:
        PIL Image: RGB 合成图片

    Raises:
        ValueError: 图片尺寸不一致
    """
    # 校验尺寸一致性
    if gray_r.size != gray_g.size or gray_r.size != gray_b.size:
        raise ValueError("图片尺寸不一致")

    # 确保灰度模式
    r = gray_r.convert('L')
    g = gray_g.convert('L')
    b = gray_b.convert('L')

    return Image.merge('RGB', (r, g, b))
```

- [ ] **步骤 4：运行测试验证通过**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py -k combine_channels -v
```

预期：全部 PASS

- [ ] **步骤 5：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现三通道合成功能"
```

---

### 任务 5：图像处理核心 - 缩略图生成

**文件：**
- 修改：`graytorgb/image_processor.py`
- 修改：`graytorgb/tests/test_image_processor.py`

- [ ] **步骤 1：编写失败的测试 - 缩略图生成**

```python
# graytorgb/tests/test_image_processor.py (追加)
from image_processor import create_thumbnail

def test_create_thumbnail():
    """测试生成缩略图"""
    img = Image.new('L', (500, 400))
    thumb = create_thumbnail(img, size=(100, 100))

    # 缩略图应保持宽高比，最长边不超过 100
    assert thumb.width <= 100
    assert thumb.height <= 100
    # 宽高比应保持 5:4
    assert abs(thumb.width / thumb.height - 500 / 400) < 0.01
```

- [ ] **步骤 2：运行测试验证失败**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_create_thumbnail -v
```

预期：FAIL

- [ ] **步骤 3：实现 create_thumbnail 函数**

```python
# graytorgb/image_processor.py (追加)

def create_thumbnail(img: Image.Image, size: Tuple[int, int] = (100, 100)) -> Image.Image:
    """
    生成保持宽高比的缩略图

    Args:
        img: 源图片
        size: 最大尺寸 (width, height)

    Returns:
        缩略图
    """
    thumb = img.copy()
    thumb.thumbnail(size, Image.Resampling.LANCZOS)
    return thumb
```

- [ ] **步骤 4：运行测试验证通过**

```bash
cd graytorgb && python -m pytest tests/test_image_processor.py::test_create_thumbnail -v
```

预期：PASS

- [ ] **步骤 5：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现缩略图生成功能"
```

---

### 任务 6：GUI - 基础窗口和布局

**文件：**
- 创建：`graytorgb/gui.py`
- 创建：`graytorgb/main.py`

- [ ] **步骤 1：创建 main.py 入口**

```python
# graytorgb/main.py
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tkinterdnd2 import TkinterDnD
from gui import GrayToRGBApp

def main():
    root = TkinterDnD.Tk()
    app = GrayToRGBApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
```

- [ ] **步骤 2：创建 gui.py 基础框架**

```python
# graytorgb/gui.py
import tkinter as tk
from tkinter import ttk
from PIL import ImageTk

class ChannelSlot(ttk.LabelFrame):
    """单个通道槽位控件"""

    def __init__(self, parent, channel_name: str):
        super().__init__(parent, text=channel_name)
        self.channel = channel_name
        self.image_path = None
        self.image = None
        self.thumbnail = None

        # 缩略图显示区
        self.preview_label = ttk.Label(self, text="拖拽图片\n到此处", width=15, anchor='center')
        self.preview_label.pack(padx=10, pady=10, expand=True)

    def set_image(self, image_path: str, image):
        """设置图片"""
        self.image_path = image_path
        self.image = image
        # 显示缩略图
        self.thumbnail = ImageTk.PhotoImage(image.resize((80, 80)))
        self.preview_label.configure(image=self.thumbnail, text='')

    def clear(self):
        """清空槽位"""
        self.image_path = None
        self.image = None
        self.thumbnail = None
        self.preview_label.configure(image='', text="拖拽图片\n到此处")


class GrayToRGBApp:
    """主应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("GrayToRGB - 灰度通道合成器")
        self.root.geometry("600x500")

        # 状态
        self.slots = {}

        self._setup_ui()

    def _setup_ui(self):
        """设置界面"""
        # 标题
        title = ttk.Label(self.root, text="通道分配（直接拖拽图片到目标通道）", font=('', 12))
        title.pack(pady=10)

        # 通道槽位区
        slots_frame = ttk.Frame(self.root)
        slots_frame.pack(fill='x', padx=20, pady=10)

        self.slots['R'] = ChannelSlot(slots_frame, 'R 通道')
        self.slots['R'].pack(side='left', padx=10, expand=True)

        self.slots['G'] = ChannelSlot(slots_frame, 'G 通道')
        self.slots['G'].pack(side='left', padx=10, expand=True)

        self.slots['B'] = ChannelSlot(slots_frame, 'B 通道')
        self.slots['B'].pack(side='left', padx=10, expand=True)

        # 预览区
        preview_frame = ttk.LabelFrame(self.root, text="合成预览")
        preview_frame.pack(fill='both', expand=True, padx=20, pady=10)

        self.preview_label = ttk.Label(preview_frame, text="请分配三张图片", anchor='center')
        self.preview_label.pack(fill='both', expand=True, padx=10, pady=10)

        # 按钮区
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill='x', padx=20, pady=10)

        self.clear_btn = ttk.Button(btn_frame, text="清空全部", command=self._on_clear)
        self.clear_btn.pack(side='left')

        self.save_btn = ttk.Button(btn_frame, text="保存合成图片", command=self._on_save, state='disabled')
        self.save_btn.pack(side='right')

    def _on_clear(self):
        """清空所有槽位"""
        for slot in self.slots.values():
            slot.clear()
        self.preview_label.configure(image='', text="请分配三张图片")
        self.save_btn.configure(state='disabled')

    def _on_save(self):
        """保存合成图片"""
        pass  # 后续实现
```

- [ ] **步骤 3：测试运行基础窗口**

```bash
cd graytorgb && python main.py
```

预期：窗口正常显示，包含三个通道槽位和预览区

- [ ] **步骤 4：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现基础窗口布局"
```

---

### 任务 7：GUI - 拖拽功能

**文件：**
- 修改：`graytorgb/gui.py`

- [ ] **步骤 1：添加拖拽支持到 ChannelSlot**

```python
# graytorgb/gui.py (修改 ChannelSlot 类)

class ChannelSlot(ttk.LabelFrame):
    """单个通道槽位控件"""

    def __init__(self, parent, channel_name: str, on_drop_callback=None):
        super().__init__(parent, text=channel_name)
        self.channel = channel_name
        self.image_path = None
        self.image = None
        self.thumbnail = None
        self.on_drop_callback = on_drop_callback

        # 缩略图显示区
        self.preview_label = ttk.Label(self, text="拖拽图片\n到此处", width=15, anchor='center')
        self.preview_label.pack(padx=10, pady=10, expand=True)

        # 注册拖拽目标
        self.preview_label.drop_target_register('*')
        self.preview_label.dnd_bind('<<Drop>>', self._on_drop)

    def _on_drop(self, event):
        """处理拖拽放下事件"""
        if self.on_drop_callback:
            self.on_drop_callback(self.channel, event.data)

    # ... 其余方法保持不变
```

- [ ] **步骤 2：在主应用中处理拖拽**

```python
# graytorgb/gui.py (修改 GrayToRGBApp 类)

import os
from image_processor import load_image, create_thumbnail, validate_dimensions, combine_channels

class GrayToRGBApp:
    """主应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("GrayToRGB - 灰度通道合成器")
        self.root.geometry("600x500")

        # 状态
        self.slots = {}
        self.combined_image = None

        self._setup_ui()

    def _setup_ui(self):
        """设置界面"""
        # ... 前面的代码保持不变 ...

        # 通道槽位区 - 添加回调
        self.slots['R'] = ChannelSlot(slots_frame, 'R 通道', on_drop_callback=self._on_image_drop)
        # ... G 和 B 同样添加回调 ...

        # ... 其余代码保持不变 ...

    def _on_image_drop(self, channel: str, file_path: str):
        """处理图片拖拽"""
        # 清理路径（tkinterdnd2 可能返回花括号包裹的路径）
        file_path = file_path.strip('{}')

        # 检查文件格式
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in {'.png', '.jpg', '.jpeg', '.bmp'}:
            return

        # 加载图片
        img = load_image(file_path)
        if img is None:
            return

        # 设置到槽位
        self.slots[channel].set_image(file_path, img)

        # 更新预览
        self._update_preview()

    def _update_preview(self):
        """更新合成预览"""
        # 检查是否三个槽位都有图片
        images = [self.slots[c].image for c in ['R', 'G', 'B']]
        if any(img is None for img in images):
            self.preview_label.configure(image='', text="请分配三张图片")
            self.save_btn.configure(state='disabled')
            return

        # 校验尺寸
        is_valid, error = validate_dimensions(images)
        if not is_valid:
            self.preview_label.configure(image='', text=error)
            self.save_btn.configure(state='disabled')
            return

        # 合成图片
        try:
            self.combined_image = combine_channels(images[0], images[1], images[2])
            # 显示预览
            preview = ImageTk.PhotoImage(self.combined_image.copy())
            preview.thumbnail((300, 200), Image.Resampling.LANCZOS)
            self.preview_photo = ImageTk.PhotoImage(preview)
            self.preview_label.configure(image=self.preview_photo, text='')
            self.save_btn.configure(state='normal')
        except Exception as e:
            self.preview_label.configure(image='', text=f"合成失败: {e}")
            self.save_btn.configure(state='disabled')
```

- [ ] **步骤 3：测试拖拽功能**

```bash
cd graytorgb && python main.py
```

手动测试：从文件管理器拖拽图片到槽位，验证缩略图显示

- [ ] **步骤 4：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现拖拽图片到通道槽位功能"
```

---

### 任务 8：GUI - 保存功能

**文件：**
- 修改：`graytorgb/gui.py`

- [ ] **步骤 1：实现保存功能**

```python
# graytorgb/gui.py (添加导入)
from tkinter import filedialog, messagebox

# 修改 _on_save 方法
def _on_save(self):
    """保存合成图片"""
    if self.combined_image is None:
        return

    # 打开保存对话框
    file_path = filedialog.asksaveasfilename(
        defaultextension='.png',
        filetypes=[('PNG 图片', '*.png')],
        title='保存合成图片'
    )

    if not file_path:
        return

    try:
        self.combined_image.save(file_path, 'PNG')
        messagebox.showinfo('成功', f'图片已保存到：{file_path}')
    except Exception as e:
        messagebox.showerror('保存失败', str(e))
```

- [ ] **步骤 2：测试保存功能**

```bash
cd graytorgb && python main.py
```

手动测试：
1. 拖入三张图片
2. 点击保存
3. 选择路径
4. 验证文件生成

- [ ] **步骤 3：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现保存合成图片功能"
```

---

### 任务 9：GUI - 槽位互换和清空

**文件：**
- 修改：`graytorgb/gui.py`

- [ ] **步骤 1：添加槽位间拖拽互换**

```python
# graytorgb/gui.py (修改 ChannelSlot 类)

class ChannelSlot(ttk.LabelFrame):
    """单个通道槽位控件"""

    def __init__(self, parent, channel_name: str, on_drop_callback=None, on_slot_swap_callback=None):
        super().__init__(parent, text=channel_name)
        self.channel = channel_name
        self.image_path = None
        self.image = None
        self.thumbnail = None
        self.on_drop_callback = on_drop_callback
        self.on_slot_swap_callback = on_slot_swap_callback

        # 缩略图显示区
        self.preview_label = ttk.Label(self, text="拖拽图片\n到此处", width=15, anchor='center')
        self.preview_label.pack(padx=10, pady=10, expand=True)

        # 注册拖拽目标和源
        self.preview_label.drop_target_register('*')
        self.preview_label.dnd_bind('<<Drop>>', self._on_drop)

        # 作为拖拽源
        self.preview_label.drag_source_register(1, '*')
        self.preview_label.dnd_bind('<<DragInit>>', self._on_drag_init)

    def _on_drag_init(self, event):
        """开始拖拽时返回数据"""
        if self.image_path:
            return (self.channel, self.image_path, self.image)
        return None

    def _on_drop(self, event):
        """处理拖拽放下事件"""
        # 检查是否是槽位互换
        if hasattr(event, 'source') and isinstance(event.source, tuple):
            source_channel, source_path, source_image = event.source
            if self.on_slot_swap_callback:
                self.on_slot_swap_callback(source_channel, self.channel)
                return

        # 普通文件拖拽
        if self.on_drop_callback:
            self.on_drop_callback(self.channel, event.data)

    # ... 其余方法保持不变 ...
```

- [ ] **步骤 2：添加右键清空菜单**

```python
# graytorgb/gui.py (修改 ChannelSlot 类)

class ChannelSlot(ttk.LabelFrame):
    # ... __init__ 中添加 ...

        # 右键菜单
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="清空", command=self.clear)

        self.preview_label.bind('<Button-3>', self._show_context_menu)

    def _show_context_menu(self, event):
        """显示右键菜单"""
        if self.image_path:
            self.context_menu.tk_popup(event.x_root, event.y_root)
```

- [ ] **步骤 3：在主应用中处理槽位互换**

```python
# graytorgb/gui.py (修改 GrayToRGBApp 类)

def _setup_ui(self):
    # ...
    # 创建槽位时传入互换回调
    for ch in ['R', 'G', 'B']:
        self.slots[ch] = ChannelSlot(
            slots_frame,
            f'{ch} 通道',
            on_drop_callback=self._on_image_drop,
            on_slot_swap_callback=self._on_slot_swap
        )
        self.slots[ch].pack(side='left', padx=10, expand=True)
    # ...

def _on_slot_swap(self, source_channel: str, target_channel: str):
    """交换两个槽位的图片"""
    src = self.slots[source_channel]
    tgt = self.slots[target_channel]

    # 交换数据
    src.image_path, tgt.image_path = tgt.image_path, src.image_path
    src.image, tgt.image = tgt.image, src.image

    # 更新显示
    if src.image:
        src.set_image(src.image_path, src.image)
    else:
        src.clear()

    if tgt.image:
        tgt.set_image(tgt.image_path, tgt.image)
    else:
        tgt.clear()

    # 更新预览
    self._update_preview()
```

- [ ] **步骤 4：测试互换和清空**

```bash
cd graytorgb && python main.py
```

手动测试：
1. 拖入三张图片
2. 拖拽一个槽位到另一个槽位，验证互换
3. 右键点击槽位，选择清空

- [ ] **步骤 5：Commit**

```bash
git add graytorgb/
git commit -m "feat: 实现槽位互换和右键清空功能"
```

---

### 任务 10：集成测试和打包

**文件：**
- 运行所有测试
- 创建打包配置

- [ ] **步骤 1：运行所有单元测试**

```bash
cd graytorgb && python -m pytest tests/ -v
```

预期：全部 PASS

- [ ] **步骤 2：创建 PyInstaller 配置**

```bash
pip install pyinstaller
```

- [ ] **步骤 3：打包测试**

```bash
cd graytorgb && pyinstaller --onefile --windowed --name GrayToRGB main.py
```

预期：生成 `dist/GrayToRGB.exe`

- [ ] **步骤 4：运行打包后的程序测试**

```bash
./dist/GrayToRGB.exe
```

手动测试完整流程

- [ ] **步骤 5：最终 Commit**

```bash
git add graytorgb/
git commit -m "chore: 完成打包配置和集成测试"
```

---

## 完成标准

- [ ] 所有单元测试通过
- [ ] 拖拽图片到槽位正常工作
- [ ] 槽位互换功能正常
- [ ] 右键清空功能正常
- [ ] 合成预览正确显示
- [ ] 保存对话框正常工作
- [ ] 打包后的 exe 可独立运行
