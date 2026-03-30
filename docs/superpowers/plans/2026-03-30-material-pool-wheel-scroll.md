# Material Pool Wheel Scroll Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 GrayToRGB 素材池增加鼠标滚轮浏览能力。

**Architecture:** 保持现有素材池 `Canvas` 结构不变，将滚轮事件换算与可滚动性判断抽成纯函数，再由 GUI 层负责绑定/解绑事件并调用 `yview_scroll`。这样既能减少 UI 侵入，也能用 `pytest` 直接覆盖核心行为。

**Tech Stack:** Python, tkinter, pytest

---

### Task 1: Add failing tests for wheel-scroll behavior

**Files:**
- Create: `graytorgb/tests/test_gui.py`
- Modify: `graytorgb/gui.py`
- Test: `graytorgb/tests/test_gui.py`

- [ ] **Step 1: Write the failing test**

```python
def test_normalize_mousewheel_delta_returns_negative_step_for_positive_delta():
    assert normalize_mousewheel_delta(SimpleNamespace(delta=120, num=None)) == -1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest graytorgb/tests/test_gui.py -q`
Expected: FAIL because helper functions do not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
def normalize_mousewheel_delta(event) -> int:
    ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest graytorgb/tests/test_gui.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add graytorgb/tests/test_gui.py graytorgb/gui.py
git commit -m "feat: add mouse wheel scrolling for material pool"
```

### Task 2: Wire wheel scrolling into the material pool canvas

**Files:**
- Modify: `graytorgb/gui.py`
- Test: `graytorgb/tests/test_gui.py`

- [ ] **Step 1: Write the failing test**

```python
def test_should_scroll_pool_returns_false_when_content_fits_viewport():
    assert should_scroll_pool((0, 0, 100, 180), 180) is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest graytorgb/tests/test_gui.py -q`
Expected: FAIL because helper does not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
def should_scroll_pool(scroll_region, viewport_height) -> bool:
    ...
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest graytorgb/tests/test_gui.py -q`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add graytorgb/tests/test_gui.py graytorgb/gui.py
git commit -m "feat: wire pool wheel events"
```

### Task 3: Verify regression safety

**Files:**
- Modify: `graytorgb/gui.py`
- Test: `graytorgb/tests/test_gui.py`

- [ ] **Step 1: Run targeted tests**

Run: `pytest graytorgb/tests/test_gui.py graytorgb/tests/test_drag_drop.py graytorgb/tests/test_image_processor.py -q`
Expected: all selected tests PASS.

- [ ] **Step 2: Inspect the final diff**

Run: `git diff -- graytorgb/gui.py graytorgb/tests/test_gui.py`
Expected: only wheel-scroll helpers/bindings and new tests are included.
