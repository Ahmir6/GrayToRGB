from __future__ import annotations

import os
import subprocess
import tkinter as tk
import uuid
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from graytorgb.drag_drop import chunk_paths, filter_supported_paths, parse_drop_files
from graytorgb.image_processor import (
    combine_channels,
    create_thumbnail,
    generate_ambient_occlusion,
    load_asset_image,
    load_image,
    split_rgb_channels,
    validate_dimensions,
)

CHANNEL_ORDER = ["R", "G", "B"]
CHANNEL_TITLES = {"R": "R 通道", "G": "G 通道", "B": "B 通道"}
SLOT_IMAGE_SIZE = (120, 120)
POOL_IMAGE_SIZE = (88, 88)
PREVIEW_IMAGE_SIZE = (420, 280)

THEME_PALETTES = {
    "light": {
        "window_bg": "#f4f6f8",
        "surface_bg": "#ffffff",
        "card_bg": "#ffffff",
        "text": "#1f2933",
        "muted_text": "#52606d",
        "border": "#cbd2d9",
        "button_bg": "#e9edf2",
        "button_active": "#d9e2ec",
        "button_pressed": "#bcccdc",
        "accent": "#2563eb",
        "canvas_bg": "#eef2f6",
        "input_bg": "#ffffff",
        "menu_bg": "#ffffff",
        "menu_fg": "#1f2933",
        "menu_active_bg": "#dbeafe",
        "menu_active_fg": "#0f172a",
    },
    "dark": {
        "window_bg": "#111827",
        "surface_bg": "#1f2937",
        "card_bg": "#1f2937",
        "text": "#f3f4f6",
        "muted_text": "#cbd5e1",
        "border": "#475569",
        "button_bg": "#334155",
        "button_active": "#475569",
        "button_pressed": "#64748b",
        "accent": "#60a5fa",
        "canvas_bg": "#0f172a",
        "input_bg": "#1f2937",
        "menu_bg": "#1f2937",
        "menu_fg": "#f8fafc",
        "menu_active_bg": "#334155",
        "menu_active_fg": "#ffffff",
    },
}

_drag_source_channel: str | None = None


@dataclass
class SlotContent:
    asset_id: str | None = None
    image: Image.Image | None = None


@dataclass
class ImageAsset:
    asset_id: str
    name: str
    image: Image.Image
    source_path: str | None = None
    generated: bool = False

    @property
    def supports_rgb_split(self) -> bool:
        return self.image.mode in {"RGB", "RGBA", "CMYK", "HSV", "LAB", "YCbCr", "P"}


def normalize_mousewheel_delta(event) -> int:
    """Normalize cross-platform mousewheel events to Tk scroll steps."""

    delta = getattr(event, "delta", 0)
    if delta:
        step_count = max(1, abs(int(delta)) // 120)
        return -step_count if delta > 0 else step_count

    button_num = getattr(event, "num", None)
    if button_num == 4:
        return -1
    if button_num == 5:
        return 1
    return 0


def should_scroll_pool(scroll_region, viewport_height: int) -> bool:
    """Return whether the pool content exceeds the visible canvas height."""

    if not scroll_region or viewport_height <= 0:
        return False
    return (scroll_region[3] - scroll_region[1]) > viewport_height


class ChannelSlot(ttk.LabelFrame):
    """Single RGB channel slot with drag/drop and context menu support."""

    def __init__(
        self,
        parent: tk.Misc,
        channel: str,
        on_file_drop,
        on_asset_drop,
        on_swap,
        on_clear,
    ) -> None:
        super().__init__(parent, text=CHANNEL_TITLES[channel], padding=10, style="Card.TLabelframe")
        self.channel = channel
        self.on_file_drop = on_file_drop
        self.on_asset_drop = on_asset_drop
        self.on_swap = on_swap
        self.on_clear = on_clear
        self.asset_id: str | None = None
        self.image: Image.Image | None = None
        self.photo: ImageTk.PhotoImage | None = None

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.preview_label = ttk.Label(
            self,
            text="拖拽图片\n到此处",
            anchor="center",
            width=18,
            justify="center",
            style="Card.TLabel",
        )
        self.preview_label.grid(row=0, column=0, sticky="nsew")

        self.filename_label = ttk.Label(self, text="未分配", anchor="center", style="Card.TLabel")
        self.filename_label.grid(row=1, column=0, pady=(8, 0), sticky="ew")

        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="清空", command=self._handle_clear)

        self._bind_drop_widget(self)
        self._bind_drop_widget(self.preview_label)
        self.preview_label.bind("<Button-3>", self._show_context_menu)
        self.bind("<Button-3>", self._show_context_menu)

    def _bind_drop_widget(self, widget: tk.Misc) -> None:
        widget.drop_target_register("DND_Files", "DND_Text")
        widget.dnd_bind("<<Drop>>", self._on_drop)
        widget.drag_source_register(1, "DND_Text")
        widget.dnd_bind("<<DragInitCmd>>", self._on_drag_init)
        widget.dnd_bind("<<DragEndCmd>>", self._on_drag_end)

    def _on_drag_init(self, _event):
        global _drag_source_channel
        if not self.asset_id:
            return None
        _drag_source_channel = self.channel
        return ("copy", "DND_Text", self.channel)

    def _on_drag_end(self, _event) -> None:
        global _drag_source_channel
        _drag_source_channel = None

    def _on_drop(self, event) -> str:
        global _drag_source_channel
        data = (event.data or "").strip()

        if _drag_source_channel and _drag_source_channel != self.channel:
            self.on_swap(_drag_source_channel, self.channel)
            _drag_source_channel = None
            return "break"

        if data.startswith("asset::"):
            self.on_asset_drop(self.channel, data.split("::", 1)[1])
            return "break"

        paths = filter_supported_paths(parse_drop_files(data))
        if paths:
            self.on_file_drop(self.channel, paths)
        return "break"

    def _show_context_menu(self, event) -> None:
        if self.asset_id:
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def _handle_clear(self) -> None:
        self.on_clear(self.channel)

    def set_content(self, asset_id: str, display_name: str, image: Image.Image) -> None:
        self.asset_id = asset_id
        self.image = image
        thumbnail = create_thumbnail(image, SLOT_IMAGE_SIZE)
        self.photo = ImageTk.PhotoImage(thumbnail)
        self.preview_label.configure(image=self.photo, text="")
        self.filename_label.configure(text=display_name)

    def clear(self) -> None:
        self.asset_id = None
        self.image = None
        self.photo = None
        self.preview_label.configure(image="", text="拖拽图片\n到此处")
        self.filename_label.configure(text="未分配")


class AssetTile(ttk.Frame):
    """Draggable thumbnail tile used in the image pool."""

    def __init__(
        self,
        parent: tk.Misc,
        asset: ImageAsset,
        on_select,
        on_save_asset,
        on_quick_save_asset,
        on_delete,
        on_open_location,
        on_split_rgb,
    ) -> None:
        super().__init__(parent, padding=6, style="AssetTile.TFrame")
        self.asset = asset
        self.on_select = on_select
        self.on_save_asset = on_save_asset
        self.on_quick_save_asset = on_quick_save_asset
        self.on_delete = on_delete
        self.on_open_location = on_open_location
        self.on_split_rgb = on_split_rgb
        self.photo: ImageTk.PhotoImage | None = None

        self.columnconfigure(0, weight=1)
        self.thumbnail_label = ttk.Label(self, anchor="center", style="Tile.TLabel")
        self.thumbnail_label.grid(row=0, column=0)

        self.name_label = ttk.Label(
            self,
            text=asset.name,
            anchor="center",
            justify="center",
            wraplength=110,
            style="Tile.TLabel",
        )
        self.name_label.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="保存素材", command=self._handle_save)
        self.context_menu.add_command(label="快速保存到原目录", command=self._handle_quick_save)
        self.context_menu.add_command(label="拆分 RGB 通道", command=self._handle_split_rgb)
        self.context_menu.add_command(label="删除素材", command=self._handle_delete)
        self.context_menu.add_command(label="查看本地位置", command=self._handle_open_location)

        self._refresh_thumbnail()
        self._bind_recursive(self)

    def _refresh_thumbnail(self) -> None:
        thumbnail = create_thumbnail(self.asset.image, POOL_IMAGE_SIZE)
        self.photo = ImageTk.PhotoImage(thumbnail)
        self.thumbnail_label.configure(image=self.photo)

    def _bind_recursive(self, widget: tk.Misc) -> None:
        widget.bind("<Button-1>", self._handle_select)
        widget.bind("<Button-3>", self._show_context_menu)
        widget.drag_source_register(1, "DND_Text")
        widget.dnd_bind("<<DragInitCmd>>", self._on_drag_init)
        widget.dnd_bind("<<DragEndCmd>>", self._on_drag_end)
        for child in widget.winfo_children():
            self._bind_recursive(child)

    def _handle_select(self, _event) -> None:
        self.on_select(self.asset.asset_id)

    def _on_drag_init(self, _event):
        self.on_select(self.asset.asset_id)
        return ("copy", "DND_Text", f"asset::{self.asset.asset_id}")

    def _on_drag_end(self, _event) -> None:
        return None

    def _show_context_menu(self, event) -> None:
        self.on_select(self.asset.asset_id)
        if not self.asset.supports_rgb_split:
            self.context_menu.entryconfigure("拆分 RGB 通道", state="disabled")
        else:
            self.context_menu.entryconfigure("拆分 RGB 通道", state="normal")
        if not self.asset.source_path:
            self.context_menu.entryconfigure("快速保存到原目录", state="disabled")
        else:
            self.context_menu.entryconfigure("快速保存到原目录", state="normal")
        if not self.asset.source_path:
            self.context_menu.entryconfigure("查看本地位置", state="disabled")
        else:
            self.context_menu.entryconfigure("查看本地位置", state="normal")
        self.context_menu.tk_popup(event.x_root, event.y_root)

    def _handle_delete(self) -> None:
        self.on_delete(self.asset.asset_id)

    def _handle_open_location(self) -> None:
        self.on_open_location(self.asset.asset_id)

    def _handle_save(self) -> None:
        self.on_save_asset(self.asset.asset_id)

    def _handle_quick_save(self) -> None:
        self.on_quick_save_asset(self.asset.asset_id)

    def _handle_split_rgb(self) -> None:
        self.on_split_rgb(self.asset.asset_id)

    def set_selected(self, selected: bool) -> None:
        self.configure(style="AssetTileSelected.TFrame" if selected else "AssetTile.TFrame")


class GrayToRGBApp:
    """Desktop application for RGB composition and AO generation."""

    def __init__(self, root: tk.Misc) -> None:
        self.root = root
        self.root.title("GrayToRGB - 灰度通道合成器")
        self.root.geometry("1220x760")
        self.root.minsize(1080, 700)

        self.slots: dict[str, ChannelSlot] = {}
        self.groups: list[dict[str, str | None]] = [self._empty_group()]
        self.current_group_index = 0
        self.assets: dict[str, ImageAsset] = {}
        self.asset_order: list[str] = []
        self.asset_tiles: dict[str, AssetTile] = {}
        self.selected_asset_id: str | None = None
        self.combined_image: Image.Image | None = None
        self.preview_photo: ImageTk.PhotoImage | None = None
        self.selected_preview_photo: ImageTk.PhotoImage | None = None
        self.status_var = tk.StringVar(value="请先导入图片。AO 图会直接进入素材池，可继续拖到 R/G/B 通道。")
        self.selected_asset_var = tk.StringVar(value="当前未选中素材")
        self.theme_mode = "light"
        self.theme_button_var = tk.StringVar()
        self._pool_mousewheel_active = False
        self.ao_radius_var = tk.IntVar(value=18)
        self.ao_strength_var = tk.DoubleVar(value=1.6)
        self.ao_invert_var = tk.BooleanVar(value=False)

        self._setup_styles()
        self._build_ui()
        self._apply_theme()
        self._render_current_group()
        self._refresh_asset_pool()

    @staticmethod
    def _empty_group() -> dict[str, str | None]:
        return {channel: None for channel in CHANNEL_ORDER}

    def _setup_styles(self) -> None:
        self.style = ttk.Style(self.root)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")
        elif "vista" in self.style.theme_names():
            self.style.theme_use("vista")
        self.style.configure("Title.TLabel", font=("Microsoft YaHei UI", 12, "bold"))
        self.style.configure("Hint.TLabel", font=("Microsoft YaHei UI", 10))
        self.style.configure("AssetTile.TFrame", relief="solid", borderwidth=1)
        self.style.configure("AssetTileSelected.TFrame", relief="solid", borderwidth=2)

    def _build_ui(self) -> None:
        root_frame = ttk.Frame(self.root, padding=16)
        root_frame.pack(fill="both", expand=True)
        root_frame.columnconfigure(0, weight=3)
        root_frame.columnconfigure(1, weight=2)
        root_frame.rowconfigure(1, weight=1)

        left_panel = ttk.Frame(root_frame)
        left_panel.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 14))
        left_panel.columnconfigure(0, weight=1)
        left_panel.rowconfigure(3, weight=1)

        header = ttk.Frame(left_panel)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="RGB 合成区", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="把素材池中的图片直接拖到 R / G / B 通道，也支持把文件直接拖进通道。",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.group_frame = ttk.Frame(left_panel)
        self.group_label = ttk.Label(self.group_frame, text="")
        self.group_label.pack(side="left")
        self.prev_btn = ttk.Button(self.group_frame, text="上一组", command=self._prev_group, width=10)
        self.prev_btn.pack(side="left", padx=(12, 6))
        self.next_btn = ttk.Button(self.group_frame, text="下一组", command=self._next_group, width=10)
        self.next_btn.pack(side="left", padx=6)
        self.export_all_btn = ttk.Button(self.group_frame, text="导出全部", command=self._export_all, width=12)
        self.export_all_btn.pack(side="left", padx=6)

        slots_frame = ttk.Frame(left_panel)
        slots_frame.grid(row=2, column=0, sticky="ew", pady=(16, 12))
        for column, channel in enumerate(CHANNEL_ORDER):
            slots_frame.columnconfigure(column, weight=1)
            slot = ChannelSlot(
                slots_frame,
                channel=channel,
                on_file_drop=self._handle_file_drop,
                on_asset_drop=self._assign_asset_to_channel,
                on_swap=self._swap_channels,
                on_clear=self._clear_channel,
            )
            slot.grid(row=0, column=column, padx=8, sticky="nsew")
            self.slots[channel] = slot

        preview_frame = ttk.LabelFrame(left_panel, text="合成预览", padding=12, style="Card.TLabelframe")
        preview_frame.grid(row=3, column=0, sticky="nsew")
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)

        self.preview_label = ttk.Label(
            preview_frame,
            text="请分配三张图片",
            anchor="center",
            justify="center",
            style="Card.TLabel",
        )
        self.preview_label.grid(row=0, column=0, sticky="nsew")

        self.status_label = ttk.Label(preview_frame, textvariable=self.status_var, style="CardHint.TLabel")
        self.status_label.grid(row=1, column=0, sticky="ew", pady=(12, 0))

        buttons = ttk.Frame(left_panel)
        buttons.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        buttons.columnconfigure(2, weight=1)

        ttk.Button(buttons, text="添加图片", command=self._add_images).grid(row=0, column=0, sticky="w")
        clear_menu_button = ttk.Menubutton(buttons, text="清空...", direction="below")
        clear_menu_button.grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.clear_menu = tk.Menu(clear_menu_button, tearoff=0)
        self.clear_menu.add_command(label="清空 RGB 合成区", command=self._clear_rgb_only)
        self.clear_menu.add_command(label="清空素材池", command=self._clear_asset_pool_only)
        self.clear_menu.add_separator()
        self.clear_menu.add_command(label="全部清空", command=self._clear_all)
        clear_menu_button.configure(menu=self.clear_menu)
        self.save_btn = ttk.Button(buttons, text="保存合成图片", command=self._save_current, state="disabled")
        self.save_btn.grid(row=0, column=3, sticky="e")

        right_panel = ttk.Frame(root_frame)
        right_panel.grid(row=0, column=1, rowspan=2, sticky="nsew")
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)

        pool_header = ttk.Frame(right_panel)
        pool_header.grid(row=0, column=0, sticky="ew")
        pool_header.columnconfigure(0, weight=1)
        ttk.Label(pool_header, text="素材池", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            pool_header,
            text="导入图片或生成 AO 后，素材会保留在这里，可反复拖拽到通道中。",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))
        self.theme_button = ttk.Button(pool_header, textvariable=self.theme_button_var, command=self._toggle_theme)
        self.theme_button.grid(row=0, column=1, rowspan=2, sticky="e", padx=(12, 0))

        pool_frame = ttk.LabelFrame(right_panel, text="已导入素材", padding=8, style="Card.TLabelframe")
        pool_frame.grid(row=1, column=0, sticky="nsew", pady=(12, 12))
        self.pool_frame = pool_frame
        pool_frame.columnconfigure(0, weight=1)
        pool_frame.rowconfigure(0, weight=1)

        self.pool_canvas = tk.Canvas(pool_frame, highlightthickness=0)
        self.pool_canvas.grid(row=0, column=0, sticky="nsew")
        pool_scrollbar = ttk.Scrollbar(pool_frame, orient="vertical", command=self.pool_canvas.yview)
        pool_scrollbar.grid(row=0, column=1, sticky="ns")
        self.pool_canvas.configure(yscrollcommand=pool_scrollbar.set)
        self.pool_inner = ttk.Frame(self.pool_canvas, style="Pool.TFrame")
        self.pool_window = self.pool_canvas.create_window((0, 0), window=self.pool_inner, anchor="nw")
        self.pool_inner.bind("<Configure>", self._sync_pool_scroll_region)
        self.pool_canvas.bind("<Configure>", self._sync_pool_width)
        self._bind_pool_drop_target(pool_frame)
        self._bind_pool_drop_target(self.pool_canvas)
        self._bind_pool_drop_target(self.pool_inner)
        self._bind_pool_mousewheel_scope(pool_frame)
        self._bind_pool_mousewheel_scope(self.pool_canvas)
        self._bind_pool_mousewheel_scope(self.pool_inner)

        ao_frame = ttk.LabelFrame(right_panel, text="AO 生成", padding=12, style="Card.TLabelframe")
        ao_frame.grid(row=2, column=0, sticky="ew")
        ao_frame.columnconfigure(0, weight=1)

        self.selected_asset_label = ttk.Label(ao_frame, textvariable=self.selected_asset_var, wraplength=320, style="Card.TLabel")
        self.selected_asset_label.grid(row=0, column=0, sticky="ew")

        self.selected_preview_label = ttk.Label(
            ao_frame,
            text="选中一张高度图后，可在这里生成 AO。",
            anchor="center",
            style="Card.TLabel",
        )
        self.selected_preview_label.grid(row=1, column=0, sticky="ew", pady=(10, 10))

        radius_row = ttk.Frame(ao_frame, style="Card.TFrame")
        radius_row.grid(row=2, column=0, sticky="ew")
        radius_row.columnconfigure(1, weight=1)
        ttk.Label(radius_row, text="AO 半径").grid(row=0, column=0, sticky="w")
        ttk.Scale(radius_row, from_=4, to=40, variable=self.ao_radius_var, orient="horizontal").grid(
            row=0, column=1, sticky="ew", padx=(12, 8)
        )
        ttk.Label(radius_row, textvariable=self.ao_radius_var, width=4).grid(row=0, column=2, sticky="e")

        strength_row = ttk.Frame(ao_frame, style="Card.TFrame")
        strength_row.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        strength_row.columnconfigure(1, weight=1)
        ttk.Label(strength_row, text="AO 强度").grid(row=0, column=0, sticky="w")
        ttk.Scale(strength_row, from_=0.6, to=3.0, variable=self.ao_strength_var, orient="horizontal").grid(
            row=0, column=1, sticky="ew", padx=(12, 8)
        )
        self.ao_strength_value = ttk.Label(strength_row, width=4)
        self.ao_strength_value.grid(row=0, column=2, sticky="e")
        self.ao_strength_var.trace_add("write", self._update_strength_label)
        self._update_strength_label()

        ttk.Checkbutton(
            ao_frame,
            text="反转高度方向",
            variable=self.ao_invert_var,
            style="Card.TCheckbutton",
        ).grid(row=4, column=0, sticky="w", pady=(8, 0))

        self.generate_ao_btn = ttk.Button(
            ao_frame,
            text="根据当前选中高度图生成 AO",
            command=self._generate_selected_ao,
            state="disabled",
        )
        self.generate_ao_btn.grid(row=5, column=0, sticky="ew", pady=(12, 0))

    def _sync_pool_scroll_region(self, _event) -> None:
        self.pool_canvas.configure(scrollregion=self.pool_canvas.bbox("all"))

    def _sync_pool_width(self, event) -> None:
        self.pool_canvas.itemconfigure(self.pool_window, width=event.width)

    def _bind_pool_drop_target(self, widget: tk.Misc) -> None:
        widget.drop_target_register("DND_Files")
        widget.dnd_bind("<<Drop>>", self._on_pool_drop)

    def _bind_pool_mousewheel_scope(self, widget: tk.Misc) -> None:
        widget.bind("<Enter>", self._activate_pool_mousewheel, add="+")
        widget.bind("<Leave>", self._defer_pool_mousewheel_release, add="+")

    def _activate_pool_mousewheel(self, _event=None) -> None:
        if self._pool_mousewheel_active:
            return
        self.root.bind_all("<MouseWheel>", self._on_pool_mousewheel, add="+")
        self.root.bind_all("<Button-4>", self._on_pool_mousewheel, add="+")
        self.root.bind_all("<Button-5>", self._on_pool_mousewheel, add="+")
        self._pool_mousewheel_active = True

    def _defer_pool_mousewheel_release(self, _event=None) -> None:
        self.root.after_idle(self._release_pool_mousewheel_if_needed)

    def _release_pool_mousewheel_if_needed(self) -> None:
        if not self._pool_mousewheel_active:
            return
        hovered_widget = self.root.winfo_containing(self.root.winfo_pointerx(), self.root.winfo_pointery())
        if self._is_pool_widget(hovered_widget):
            return
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")
        self._pool_mousewheel_active = False

    def _is_pool_widget(self, widget: tk.Misc | None) -> bool:
        current = widget
        while current is not None:
            if current == self.pool_frame:
                return True
            current = getattr(current, "master", None)
        return False

    def _on_pool_mousewheel(self, event):
        hovered_widget = self.root.winfo_containing(self.root.winfo_pointerx(), self.root.winfo_pointery())
        if not self._is_pool_widget(hovered_widget):
            return None

        scroll_units = normalize_mousewheel_delta(event)
        if not scroll_units:
            return None

        if not should_scroll_pool(self.pool_canvas.bbox("all"), self.pool_canvas.winfo_height()):
            return "break"

        self.pool_canvas.yview_scroll(scroll_units, "units")
        return "break"

    def _toggle_theme(self) -> None:
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        self._apply_theme()

    def _apply_theme(self) -> None:
        palette = THEME_PALETTES[self.theme_mode]
        self.theme_button_var.set("切换到浅色模式" if self.theme_mode == "dark" else "切换到深色模式")
        self.root.configure(background=palette["window_bg"])

        self.style.configure(".", background=palette["window_bg"], foreground=palette["text"])
        self.style.configure("TFrame", background=palette["window_bg"])
        self.style.configure("Card.TFrame", background=palette["card_bg"])
        self.style.configure("Pool.TFrame", background=palette["canvas_bg"])
        self.style.configure("TLabel", background=palette["window_bg"], foreground=palette["text"])
        self.style.configure("Title.TLabel", background=palette["window_bg"], foreground=palette["text"])
        self.style.configure("Hint.TLabel", background=palette["window_bg"], foreground=palette["muted_text"])
        self.style.configure("Card.TLabelframe", background=palette["window_bg"], bordercolor=palette["border"])
        self.style.configure("Card.TLabelframe.Label", background=palette["window_bg"], foreground=palette["text"])
        self.style.configure("Card.TLabel", background=palette["card_bg"], foreground=palette["text"])
        self.style.configure("CardHint.TLabel", background=palette["card_bg"], foreground=palette["muted_text"])
        self.style.configure("Tile.TLabel", background=palette["surface_bg"], foreground=palette["text"])
        self.style.configure(
            "AssetTile.TFrame",
            background=palette["surface_bg"],
            relief="solid",
            borderwidth=1,
            bordercolor=palette["border"],
        )
        self.style.configure(
            "AssetTileSelected.TFrame",
            background=palette["surface_bg"],
            relief="solid",
            borderwidth=2,
            bordercolor=palette["accent"],
        )
        self.style.configure(
            "TButton",
            background=palette["button_bg"],
            foreground=palette["text"],
            bordercolor=palette["border"],
            focuscolor=palette["accent"],
        )
        self.style.map(
            "TButton",
            background=[("active", palette["button_active"]), ("pressed", palette["button_pressed"])],
            foreground=[("disabled", palette["muted_text"])],
        )
        self.style.configure(
            "TMenubutton",
            background=palette["button_bg"],
            foreground=palette["text"],
            bordercolor=palette["border"],
        )
        self.style.map(
            "TMenubutton",
            background=[("active", palette["button_active"]), ("pressed", palette["button_pressed"])],
        )
        self.style.configure("Card.TCheckbutton", background=palette["card_bg"], foreground=palette["text"])
        self.style.map("Card.TCheckbutton", foreground=[("active", palette["text"])])
        self.style.configure(
            "TScale",
            background=palette["card_bg"],
            troughcolor=palette["button_bg"],
            bordercolor=palette["border"],
        )
        self.style.configure(
            "Horizontal.TScrollbar",
            background=palette["button_bg"],
            troughcolor=palette["canvas_bg"],
            arrowcolor=palette["text"],
        )
        self.style.configure(
            "Vertical.TScrollbar",
            background=palette["button_bg"],
            troughcolor=palette["canvas_bg"],
            arrowcolor=palette["text"],
        )

        self.pool_canvas.configure(background=palette["canvas_bg"], highlightbackground=palette["border"])
        self._style_menu(self.clear_menu)
        for slot in self.slots.values():
            self._style_menu(slot.context_menu)
        for tile in self.asset_tiles.values():
            self._style_menu(tile.context_menu)

    def _style_menu(self, menu: tk.Menu) -> None:
        palette = THEME_PALETTES[self.theme_mode]
        menu.configure(
            background=palette["menu_bg"],
            foreground=palette["menu_fg"],
            activebackground=palette["menu_active_bg"],
            activeforeground=palette["menu_active_fg"],
            relief="flat",
            borderwidth=1,
        )

    def _update_strength_label(self, *_args) -> None:
        self.ao_strength_value.configure(text=f"{self.ao_strength_var.get():.1f}")

    def _get_current_group(self) -> dict[str, str | None]:
        return self.groups[self.current_group_index]

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    def _register_asset(
        self,
        image: Image.Image,
        display_name: str,
        source_path: str | None = None,
        generated: bool = False,
    ) -> str:
        asset_id = uuid.uuid4().hex
        self.assets[asset_id] = ImageAsset(
            asset_id=asset_id,
            name=display_name,
            image=image.copy(),
            source_path=source_path,
            generated=generated,
        )
        self.asset_order.append(asset_id)
        return asset_id

    def _import_paths_to_pool(self, paths: list[str]) -> list[str]:
        imported_ids: list[str] = []
        for path in paths:
            image = load_asset_image(path)
            if image is None:
                continue
            imported_ids.append(self._register_asset(image, Path(path).name, source_path=path))
        if imported_ids:
            self._refresh_asset_pool()
            self._select_asset(imported_ids[-1])
        return imported_ids

    def _refresh_asset_pool(self) -> None:
        for child in self.pool_inner.winfo_children():
            child.destroy()
        self.asset_tiles.clear()

        if not self.asset_order:
            placeholder = ttk.Label(
                self.pool_inner,
                text="暂无素材\n点击“添加图片”或把图片拖到通道里导入",
                anchor="center",
                justify="center",
                style="Hint.TLabel",
            )
            placeholder.grid(row=0, column=0, padx=12, pady=24, sticky="nsew")
            return

        for index, asset_id in enumerate(self.asset_order):
            asset = self.assets[asset_id]
            tile = AssetTile(
                self.pool_inner,
                asset=asset,
                on_select=self._select_asset,
                on_save_asset=self._save_asset,
                on_quick_save_asset=self._quick_save_asset,
                on_delete=self._delete_asset,
                on_open_location=self._open_asset_location,
                on_split_rgb=self._split_asset_rgb_channels,
            )
            row = index // 2
            column = index % 2
            tile.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)
            self.asset_tiles[asset_id] = tile
            tile.set_selected(asset_id == self.selected_asset_id)
            self._style_menu(tile.context_menu)

        for column in range(2):
            self.pool_inner.columnconfigure(column, weight=1)

    def _select_asset(self, asset_id: str | None) -> None:
        self.selected_asset_id = asset_id if asset_id in self.assets else None
        for current_id, tile in self.asset_tiles.items():
            tile.set_selected(current_id == self.selected_asset_id)

        if self.selected_asset_id is None:
            self.selected_asset_var.set("当前未选中素材")
            self.selected_preview_photo = None
            self.selected_preview_label.configure(image="", text="选中一张高度图后，可在这里生成 AO。")
            self.generate_ao_btn.configure(state="disabled")
            return

        asset = self.assets[self.selected_asset_id]
        suffix = "（AO）" if asset.generated else ""
        self.selected_asset_var.set(f"当前素材：{asset.name}{suffix}")
        preview = create_thumbnail(asset.image, size=(210, 160))
        self.selected_preview_photo = ImageTk.PhotoImage(preview)
        self.selected_preview_label.configure(image=self.selected_preview_photo, text="")
        self.generate_ao_btn.configure(state="normal")

    def _on_pool_drop(self, event) -> str:
        paths = filter_supported_paths(parse_drop_files((event.data or "").strip()))
        if not paths:
            self._set_status("拖入的文件里没有可用图片。")
            return "break"

        imported_ids = self._import_paths_to_pool(paths)
        if imported_ids:
            self._set_status(f"已拖拽导入 {len(imported_ids)} 张图片到素材池。")
        return "break"

    def _render_current_group(self) -> None:
        group = self._get_current_group()
        loaded_images: dict[str, SlotContent] = {}

        for channel in CHANNEL_ORDER:
            slot = self.slots[channel]
            asset_id = group[channel]
            asset = self.assets.get(asset_id) if asset_id else None
            if asset is None:
                group[channel] = None
                slot.clear()
                loaded_images[channel] = SlotContent()
                continue

            slot.set_content(asset.asset_id, asset.name, asset.image)
            loaded_images[channel] = SlotContent(asset_id=asset.asset_id, image=asset.image)

        self._update_navigation()
        self._update_preview(loaded_images)

    def _update_navigation(self) -> None:
        if len(self.groups) > 1:
            self.group_frame.grid(row=1, column=0, sticky="w", pady=(10, 0))
            self.group_label.configure(text=f"分组 {self.current_group_index + 1} / {len(self.groups)}")
            self.prev_btn.configure(state="normal" if self.current_group_index > 0 else "disabled")
            self.next_btn.configure(state="normal" if self.current_group_index < len(self.groups) - 1 else "disabled")
            self.export_all_btn.configure(state="normal")
        else:
            self.group_frame.grid_forget()

    def _update_preview(self, loaded_images: dict[str, SlotContent] | None = None) -> None:
        if loaded_images is None:
            loaded_images = {
                channel: SlotContent(asset_id=self.slots[channel].asset_id, image=self.slots[channel].image)
                for channel in CHANNEL_ORDER
            }

        images = [loaded_images[channel].image for channel in CHANNEL_ORDER]
        if any(image is None for image in images):
            self.combined_image = None
            self.preview_photo = None
            self.preview_label.configure(image="", text="请分配三张图片")
            self.save_btn.configure(state="disabled")
            self._set_status("请先把三张图片分别放入 R、G、B 通道。")
            return

        is_valid, error = validate_dimensions([image for image in images if image is not None])
        if not is_valid:
            self.combined_image = None
            self.preview_photo = None
            self.preview_label.configure(image="", text=error or "图片尺寸不一致")
            self.save_btn.configure(state="disabled")
            self._set_status(error or "图片尺寸不一致，无法合成。")
            return

        try:
            self.combined_image = combine_channels(images[0], images[1], images[2])
        except ValueError as error:
            self.combined_image = None
            self.preview_photo = None
            self.preview_label.configure(image="", text=str(error))
            self.save_btn.configure(state="disabled")
            self._set_status(str(error))
            return

        preview_image = create_thumbnail(self.combined_image, PREVIEW_IMAGE_SIZE)
        self.preview_photo = ImageTk.PhotoImage(preview_image)
        self.preview_label.configure(image=self.preview_photo, text="")
        self.save_btn.configure(state="normal")
        self._set_status("预览已更新，可以保存当前分组，或继续从素材池拖拽图片调整通道。")

    def _add_images(self) -> None:
        paths = filedialog.askopenfilenames(
            title="选择图片",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")],
        )
        supported_paths = filter_supported_paths(list(paths))
        if not supported_paths:
            return

        imported_ids = self._import_paths_to_pool(supported_paths)
        if imported_ids:
            self._set_status(f"已导入 {len(imported_ids)} 张图片到素材池。")

    def _handle_file_drop(self, channel: str, paths: list[str]) -> None:
        supported_paths = filter_supported_paths(paths)
        if not supported_paths:
            return
        self._apply_paths(channel, supported_paths)

    def _apply_paths(self, channel: str, paths: list[str]) -> None:
        imported_ids = self._import_paths_to_pool(paths)
        if not imported_ids:
            self._set_status("没有可用的图片被导入。")
            return

        if len(imported_ids) >= 3:
            groups = chunk_paths(imported_ids, group_size=3)
            if groups:
                self.groups = [
                    {slot_channel: group[index] for index, slot_channel in enumerate(CHANNEL_ORDER)}
                    for group in groups
                ]
                self.current_group_index = 0
                self._render_current_group()
                self._set_status(f"已导入 {len(self.groups)} 组图片，可逐组调整后导出。")
                return

        self._assign_asset_ids_to_current_group(channel, imported_ids)
        self._render_current_group()

    def _assign_asset_ids_to_current_group(self, start_channel: str, asset_ids: list[str]) -> None:
        group = self._get_current_group()
        start_index = CHANNEL_ORDER.index(start_channel)
        ordered_channels = CHANNEL_ORDER[start_index:] + CHANNEL_ORDER[:start_index]

        for channel, asset_id in zip(ordered_channels, asset_ids):
            group[channel] = asset_id

        self._set_status(f"已更新当前分组：{len(asset_ids)} 张图片。")

    def _assign_asset_to_channel(self, channel: str, asset_id: str) -> None:
        if asset_id not in self.assets:
            return
        self._get_current_group()[channel] = asset_id
        self._select_asset(asset_id)
        self._render_current_group()
        self._set_status(f"{self.assets[asset_id].name} 已放入 {channel} 通道。")

    def _swap_channels(self, source_channel: str, target_channel: str) -> None:
        group = self._get_current_group()
        group[source_channel], group[target_channel] = group[target_channel], group[source_channel]
        self._render_current_group()
        self._set_status(f"已交换 {source_channel} 与 {target_channel} 通道。")

    def _clear_channel(self, channel: str) -> None:
        self._get_current_group()[channel] = None
        self._render_current_group()
        self._set_status(f"{channel} 通道已清空。")

    def _clear_rgb_only(self) -> None:
        self.groups = [self._empty_group()]
        self.current_group_index = 0
        self.combined_image = None
        self.preview_photo = None
        self._render_current_group()
        self._set_status("已清空 RGB 合成区，素材池保留不变。")

    def _clear_asset_pool_only(self) -> None:
        self.assets.clear()
        self.asset_order.clear()
        self.asset_tiles.clear()
        self.selected_asset_id = None
        for group in self.groups:
            for channel in CHANNEL_ORDER:
                group[channel] = None
        self.combined_image = None
        self.preview_photo = None
        self.selected_preview_photo = None
        self._refresh_asset_pool()
        self._select_asset(None)
        self._render_current_group()
        self._set_status("已清空素材池，RGB 合成区中的引用也已同步清除。")

    def _clear_all(self) -> None:
        self.groups = [self._empty_group()]
        self.current_group_index = 0
        self.assets.clear()
        self.asset_order.clear()
        self.asset_tiles.clear()
        self.selected_asset_id = None
        self.combined_image = None
        self.preview_photo = None
        self.selected_preview_photo = None
        self._refresh_asset_pool()
        self._select_asset(None)
        self._render_current_group()
        self._set_status("已清空素材池、所有分组和当前预览。")

    def _delete_asset(self, asset_id: str) -> None:
        asset = self.assets.get(asset_id)
        if asset is None:
            return

        self.asset_order = [current_id for current_id in self.asset_order if current_id != asset_id]
        self.assets.pop(asset_id, None)
        self.asset_tiles.pop(asset_id, None)

        for group in self.groups:
            for channel in CHANNEL_ORDER:
                if group[channel] == asset_id:
                    group[channel] = None

        if self.selected_asset_id == asset_id:
            self.selected_asset_id = None

        self._refresh_asset_pool()
        self._select_asset(self.asset_order[-1] if self.asset_order else None)
        self._render_current_group()
        self._set_status(f"已删除素材：{asset.name}")

    def _open_asset_location(self, asset_id: str) -> None:
        asset = self.assets.get(asset_id)
        if asset is None or not asset.source_path:
            messagebox.showinfo("无法定位", "这个素材是应用内生成的，当前没有对应的本地原图路径。")
            return

        source_path = Path(asset.source_path)
        if not source_path.exists():
            messagebox.showerror("定位失败", f"文件不存在：{source_path}")
            return

        try:
            subprocess.Popen(["explorer", "/select,", str(source_path)])
        except OSError as error:
            messagebox.showerror("定位失败", str(error))
            return

        self._set_status(f"已打开素材位置：{source_path}")

    def _save_asset(self, asset_id: str) -> None:
        asset = self.assets.get(asset_id)
        if asset is None:
            return

        default_name = asset.name if asset.name.lower().endswith(".png") else f"{Path(asset.name).stem}.png"
        file_path = filedialog.asksaveasfilename(
            title="保存素材",
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png"), ("BMP 图片", "*.bmp"), ("JPEG 图片", "*.jpg")],
        )
        if not file_path:
            return

        output_path = Path(file_path)
        self._save_asset_to_path(asset, output_path)

    def _resolve_conflict_path(self, target_path: Path) -> Path | None:
        if not target_path.exists():
            return target_path

        decision = messagebox.askyesnocancel(
            "文件已存在",
            f"文件已存在：\n{target_path}\n\n选择“是”直接覆盖，选择“否”自动加序号，选择“取消”放弃保存。",
        )
        if decision is None:
            return None
        if decision is True:
            return target_path

        stem = target_path.stem
        suffix = target_path.suffix
        parent = target_path.parent
        index = 1
        while True:
            candidate = parent / f"{stem}_{index}{suffix}"
            if not candidate.exists():
                return candidate
            index += 1

    @staticmethod
    def _get_save_format(output_path: Path) -> str:
        return {
            ".png": "PNG",
            ".bmp": "BMP",
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
        }.get(output_path.suffix.lower(), "PNG")

    def _save_asset_to_path(self, asset: ImageAsset, target_path: Path) -> None:
        resolved_path = self._resolve_conflict_path(target_path)
        if resolved_path is None:
            return

        save_format = self._get_save_format(resolved_path)
        image_to_save = asset.image.convert("RGB") if save_format == "JPEG" else asset.image

        try:
            image_to_save.save(resolved_path, save_format)
        except OSError as error:
            messagebox.showerror("保存失败", str(error))
            return

        self._set_status(f"素材已保存到 {resolved_path}")
        messagebox.showinfo("保存成功", f"素材已保存到：{resolved_path}")

    def _quick_save_asset(self, asset_id: str) -> None:
        asset = self.assets.get(asset_id)
        if asset is None or not asset.source_path:
            messagebox.showinfo("无法快速保存", "当前素材没有可用的原始目录。")
            return

        source_path = Path(asset.source_path)
        target_dir = source_path.parent
        target_path = target_dir / asset.name
        if target_path.suffix.lower() not in {".png", ".bmp", ".jpg", ".jpeg"}:
            target_path = target_dir / f"{Path(asset.name).stem}.png"
        self._save_asset_to_path(asset, target_path)

    def _split_asset_rgb_channels(self, asset_id: str) -> None:
        asset = self.assets.get(asset_id)
        if asset is None:
            return
        if not asset.supports_rgb_split:
            messagebox.showinfo("无法拆分", "当前素材不是可拆分的 RGB 彩色图。")
            return

        split_channels = split_rgb_channels(asset.image)
        created_ids: list[str] = []
        base_name = Path(asset.name).stem
        for channel in CHANNEL_ORDER:
            channel_image = split_channels[channel]
            created_ids.append(
                self._register_asset(
                    channel_image,
                    f"{base_name}_{channel}.png",
                    source_path=asset.source_path,
                    generated=True,
                )
            )

        self._refresh_asset_pool()
        self._select_asset(created_ids[-1] if created_ids else None)
        self._set_status(f"已从 {asset.name} 拆分出 R / G / B 三张通道图，可直接拖入合成区。")

    def _prev_group(self) -> None:
        if self.current_group_index > 0:
            self.current_group_index -= 1
            self._render_current_group()

    def _next_group(self) -> None:
        if self.current_group_index < len(self.groups) - 1:
            self.current_group_index += 1
            self._render_current_group()

    def _generate_selected_ao(self) -> None:
        if self.selected_asset_id is None or self.selected_asset_id not in self.assets:
            return

        asset = self.assets[self.selected_asset_id]
        try:
            ao_image = generate_ambient_occlusion(
                asset.image,
                radius=int(round(self.ao_radius_var.get())),
                strength=float(self.ao_strength_var.get()),
                invert_height=self.ao_invert_var.get(),
            )
        except ValueError as error:
            messagebox.showerror("AO 生成失败", str(error))
            return

        ao_name = f"{Path(asset.name).stem}_ao.png"
        ao_asset_id = self._register_asset(ao_image, ao_name, source_path=asset.source_path, generated=True)
        self._refresh_asset_pool()
        self._select_asset(ao_asset_id)
        self._set_status("AO 图已生成并加入素材池，可直接拖到 R/G/B 通道继续合成。")

    def _save_current(self) -> None:
        if self.combined_image is None:
            return

        file_path = filedialog.asksaveasfilename(
            title="保存合成图片",
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png")],
        )
        if not file_path:
            return

        try:
            self.combined_image.save(file_path, "PNG")
        except OSError as error:
            messagebox.showerror("保存失败", str(error))
            return

        messagebox.showinfo("保存成功", f"图片已保存到：{file_path}")
        self._set_status(f"当前分组合成图已保存到 {file_path}")

    def _export_all(self) -> None:
        if not self.groups:
            return

        save_dir = filedialog.askdirectory(title="选择导出目录")
        if not save_dir:
            return

        exported = 0
        skipped = 0
        for index, group in enumerate(self.groups, start=1):
            images: list[Image.Image] = []
            valid_group = True
            for channel in CHANNEL_ORDER:
                asset_id = group[channel]
                asset = self.assets.get(asset_id) if asset_id else None
                if asset is None:
                    valid_group = False
                    break
                images.append(asset.image)

            if not valid_group:
                skipped += 1
                continue

            is_valid, _ = validate_dimensions(images)
            if not is_valid:
                skipped += 1
                continue

            combined = combine_channels(images[0], images[1], images[2])
            output_path = Path(save_dir) / f"combined_group_{index:03d}.png"
            combined.save(output_path, "PNG")
            exported += 1

        messagebox.showinfo("批量导出完成", f"成功导出 {exported} 组，跳过 {skipped} 组。")
        self._set_status(f"批量导出完成：成功 {exported} 组，跳过 {skipped} 组。")
