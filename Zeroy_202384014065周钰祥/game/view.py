"""tkinter view for Nokia Snake.

This class only draws and routes pointer clicks.  It reads a frozen
``ViewState`` snapshot and never changes the game model, score storage or
flow state directly.
"""

from __future__ import annotations

import time
import tkinter as tk
import tkinter.font as tkfont
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Mapping, Sequence

from .contracts import Coord
from .policies import DIFFICULTIES, DIFFICULTY_ORDER

APP_TITLE = "NOKIA SNAKE · 经典贪吃蛇"
APP_DIR = Path(__file__).resolve().parent.parent

CANVAS_W, CANVAS_H = 760, 850
COLS, ROWS, CELL = 20, 14, 28
PLAY_W, PLAY_H = COLS * CELL, ROWS * CELL

# 屏幕（LCD）与游戏区域
SCREEN_X, SCREEN_Y = 70, 112
SCREEN_W, SCREEN_H = 620, 476
PLAY_X = SCREEN_X + 30
PLAY_Y = SCREEN_Y + 46

# 经典诺基亚 LCD 配色
LCD = "#b9c7a1"
LCD_LIGHT = "#c9d5b3"
LCD_DARKEST = "#20291c"
LCD_DARK = "#2c3725"
LCD_MID = "#66745a"
LCD_FAINT = "#a2b18a"
LCD_HILITE = "#e1e8ce"

SHELL = "#232c30"
SHELL_EDGE = "#4c5a61"
SHELL_DARK = "#151b1e"
SHELL_KEY = "#303b40"
SHELL_KEY_EDGE = "#4b5a61"
SHELL_TEXT = "#aebcc2"


PIXEL_FONT: dict[str, tuple[str, ...]] = {
    " ": ("00000",) * 7,
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "-": ("00000", "00000", "11111", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


# ---------------------------------------------------------------------------
# 游戏
# ---------------------------------------------------------------------------



@dataclass(frozen=True)
class ViewState:
    """Read-only data needed to draw one frame."""

    state: str
    difficulty: str = "classic"
    sound_on: bool = True
    scores: Mapping[str, int] = field(default_factory=dict)
    snake: Sequence[Coord] = ()
    direction: Coord = (1, 0)
    food: Coord | None = None
    bonus: Coord | None = None
    bonus_ttl: int = 0
    score: int = 0
    level: int = 1
    countdown: int = 3
    death_reason: str = ""
    last_score: int = 0
    new_best: bool = False
    toast: str = ""


class SnakeView:
    """Canvas renderer and mouse-hit router for the Nokia-style phone."""

    def __init__(self, root: tk.Tk, actions: Mapping[str, Callable]) -> None:
        self.root = root
        self._actions = dict(actions)
        self.root.title(APP_TITLE)
        self.root.configure(bg="#0b0e0f")
        self.root.resizable(False, False)

        self._make_icon()
        self._center_window()
        self.canvas = tk.Canvas(
            root,
            width=CANVAS_W,
            height=CANVAS_H,
            bg="#0b0e0f",
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.focus_set()
        self.font_cn = self._choose_font(
            ["Microsoft YaHei UI", "Microsoft YaHei", "SimHei", "TkDefaultFont"]
        )
        self.font_mono = self._choose_font(
            ["Consolas", "Cascadia Mono", "Courier New"]
        )
        self.snapshot = ViewState(state="menu")
        self._buttons: list[tuple[int, int, int, int, Callable[[], None]]] = []
        self._draw_phone()
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)

    def focus_game(self) -> None:
        self._focus_game()

    def render(self, snapshot: ViewState) -> None:
        """Redraw the LCD from a read-only snapshot."""
        self.snapshot = snapshot
        self._buttons = []
        self.canvas.delete("lcd")
        self._draw_lcd_base()
        if snapshot.state == "menu":
            self._draw_menu()
        else:
            self._draw_game()
        self._buttons.extend(
            [
                (102, 618, 232, 651, self._actions["soft_back"]),
                (528, 618, 658, 651, self._actions["toggle_pause"]),
                (310, 610, 450, 674, self._actions["soft_ok"]),
            ]
        )

    def _center_window(self) -> None:
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, (sw - CANVAS_W) // 2)
        # 预留一点标题栏和任务栏空间，同时确保在 900px 左右的工作区也能完整显示
        y = max(0, min((sh - CANVAS_H) // 2 - 20, 12))
        self.root.geometry(f"{CANVAS_W}x{CANVAS_H}+{x}+{y}")

    def _make_icon(self) -> None:
        """使用 snake.ico；如果缺失，则用像素画生成一个蛇形窗口图标。"""
        icon_path = APP_DIR / "snake.ico"
        if icon_path.exists():
            try:
                self.root.iconbitmap(default=str(icon_path))
                return
            except tk.TclError:
                pass
        try:
            icon = tk.PhotoImage(width=32, height=32)
            icon.put(LCD, to=(0, 0, 32, 32))
            icon.put(LCD_DARKEST, to=(0, 0, 32, 3))
            icon.put(LCD_DARKEST, to=(0, 29, 32, 32))
            icon.put(LCD_DARKEST, to=(0, 0, 3, 32))
            icon.put(LCD_DARKEST, to=(29, 0, 32, 32))
            body = [(7, 16), (12, 16), (17, 16), (22, 16), (22, 11), (17, 11), (12, 11)]
            for i, (x, y) in enumerate(body):
                color = LCD_DARK if i % 2 == 0 else LCD_MID
                icon.put(color, to=(x, y, x + 5, y + 5))
            icon.put(LCD_LIGHT, to=(23, 12, 25, 14))
            icon.put(LCD_LIGHT, to=(23, 15, 25, 17))
            icon.put(LCD_DARK, to=(26, 19, 29, 22))
            self.root.iconphoto(True, icon)
            self._icon = icon  # type: ignore[attr-defined]
        except tk.TclError:
            pass

    def _choose_font(self, candidates: list[str]) -> str:
        try:
            available = set(tkfont.families(self.root))
        except tk.TclError:
            return "TkDefaultFont"
        for name in candidates:
            if name in available:
                return name
        return "TkDefaultFont"

    def _focus_game(self) -> None:
        try:
            self.root.lift()
            self.root.focus_force()
            self.canvas.focus_set()
        except tk.TclError:
            pass

    def _round_rect(self, x1: float, y1: float, x2: float, y2: float, r: float, **kwargs):
        """圆角矩形（用平滑多边形模拟）。"""
        r = min(r, abs(x2 - x1) / 2, abs(y2 - y1) / 2)
        pts = [
            x1 + r,
            y1,
            x2 - r,
            y1,
            x2,
            y1,
            x2,
            y1 + r,
            x2,
            y2 - r,
            x2,
            y2,
            x2 - r,
            y2,
            x1 + r,
            y2,
            x1,
            y2,
            x1,
            y2 - r,
            x1,
            y1 + r,
            x1,
            y1,
        ]
        return self.canvas.create_polygon(
            pts, smooth=True, splinesteps=28, **kwargs
        )

    def _text(
        self,
        x: float,
        y: float,
        text: str,
        size: int = 10,
        color: str = LCD_DARKEST,
        weight: str = "normal",
        anchor: str = "center",
        tag: str = "lcd",
        family: str | None = None,
    ):
        return self.canvas.create_text(
            x,
            y,
            text=text,
            fill=color,
            font=(family or self.font_cn, size, weight),
            anchor=anchor,
            tags=tag,
        )

    def _mono(
        self,
        x: float,
        y: float,
        text: str,
        size: int = 9,
        color: str = LCD_DARKEST,
        weight: str = "bold",
        anchor: str = "center",
        tag: str = "lcd",
    ):
        return self._text(x, y, text, size, color, weight, anchor, tag, self.font_mono)

    def _pixel_width(self, text: str, scale: int) -> int:
        if not text:
            return 0
        return len(text) * 5 * scale + (len(text) - 1) * scale

    def _pixel_text(
        self,
        text: str,
        x: float,
        y: float,
        scale: int = 2,
        color: str = LCD_DARKEST,
        anchor: str = "lt",
        tag: str = "lcd",
    ):
        """绘制 5x7 点阵字。x/y 为左上角，anchor 支持 lt / mt / rt。"""
        text = text.upper()
        width = self._pixel_width(text, scale)
        if anchor == "mt":
            x -= width / 2
        elif anchor == "rt":
            x -= width
        cx = int(x)
        for ch in text:
            glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        px = cx + col * scale
                        py = int(y) + row * scale
                        self.canvas.create_rectangle(
                            px,
                            py,
                            px + scale,
                            py + scale,
                            fill=color,
                            outline="",
                            tags=tag,
                        )
            cx += 6 * scale
        return width

    def _button(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        text: str,
        action: Callable[[], None],
        *,
        filled: bool = False,
        font_size: int = 11,
    ) -> None:
        if filled:
            self._round_rect(
                x1 + 3,
                y1 + 3,
                x2 + 3,
                y2 + 3,
                9,
                fill=LCD_MID,
                outline="",
                tags="lcd",
            )
            self._round_rect(
                x1,
                y1,
                x2,
                y2,
                9,
                fill=LCD_DARKEST,
                outline=LCD_DARKEST,
                width=1,
                tags="lcd",
            )
            self._text(
                (x1 + x2) // 2,
                (y1 + y2) // 2,
                text,
                font_size,
                LCD,
                "bold",
                family=self.font_cn,
            )
        else:
            self._round_rect(
                x1,
                y1,
                x2,
                y2,
                9,
                fill="",
                outline=LCD_DARKEST,
                width=2,
                tags="lcd",
            )
            self._text(
                (x1 + x2) // 2,
                (y1 + y2) // 2,
                text,
                font_size,
                LCD_DARKEST,
                "bold",
                family=self.font_cn,
            )
        self._buttons.append((x1, y1, x2, y2, action))

    def _draw_phone(self) -> None:
        c = self.canvas
        # 桌面上的柔和阴影
        self._round_rect(30, 28, 744, 846, 62, fill="#060809", outline="")
        self._round_rect(22, 18, 738, 838, 58, fill=SHELL, outline=SHELL_EDGE, width=2)
        self._round_rect(26, 22, 734, 834, 54, fill="#1b2327", outline="")
        self._round_rect(22, 18, 738, 838, 58, fill="", outline="#0e1315", width=7)

        # 顶部高光与品牌
        c.create_line(48, 37, 712, 37, fill="#374349", width=2)
        self._text(380, 55, "NOKIA", 19, "#d7dfe2", "bold", tag="phone", family=self.font_mono)
        self._text(632, 55, "3310", 8, "#78878e", "bold", tag="phone", family=self.font_mono)

        # 听筒
        self._round_rect(350, 76, 410, 84, 4, fill="#101518", outline="#39454b", width=1)
        for i in range(3):
            c.create_oval(
                361 + i * 10,
                78,
                365 + i * 10,
                82,
                fill="#2f3a3f",
                outline="",
            )

        # 屏幕外框
        self._round_rect(47, 90, 713, 611, 24, fill="#0b0f11", outline="#45535a", width=2)
        self._round_rect(56, 98, 704, 602, 19, fill="#151c1f", outline="#303b40", width=1)
        c.create_line(67, 103, 693, 103, fill="#253034", width=2)
        c.create_line(67, 596, 693, 596, fill="#080b0c", width=2)

        # 软键
        self._round_rect(102, 618, 232, 651, 15, fill=SHELL_KEY, outline=SHELL_KEY_EDGE, width=1)
        self._text(167, 634, "菜单", 8, SHELL_TEXT, tag="phone", family=self.font_cn)
        self._round_rect(528, 618, 658, 651, 15, fill=SHELL_KEY, outline=SHELL_KEY_EDGE, width=1)
        self._text(593, 634, "暂停", 8, SHELL_TEXT, tag="phone", family=self.font_cn)

        # 导航键
        self._round_rect(310, 610, 450, 674, 25, fill="#3a464b", outline="#596970", width=1)
        self._round_rect(317, 616, 443, 668, 21, fill="#2b363b", outline="#1a2225", width=1)
        self._round_rect(334, 628, 426, 656, 12, fill="#20282c", outline="#435158", width=1)
        self._text(
            380,
            641,
            "OK",
            9,
            "#c3d0d4",
            "bold",
            tag="phone",
            family=self.font_mono,
        )

        # 键盘
        key_w, key_h = 62, 28
        xs = [286, 349, 412]
        ys = [690, 724, 758, 792]
        labels = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["*", "0", "#"]]
        for row, labels_row in enumerate(labels):
            for col, label in enumerate(labels_row):
                x = xs[col]
                y = ys[row]
                self._round_rect(
                    x,
                    y,
                    x + key_w,
                    y + key_h,
                    9,
                    fill=SHELL_KEY,
                    outline=SHELL_KEY_EDGE,
                    width=1,
                )
                self._text(
                    x + key_w / 2,
                    y + key_h / 2,
                    label,
                    9,
                    "#9dabb1",
                    "bold",
                    tag="phone",
                    family=self.font_mono,
                )

    def _on_click(self, event: tk.Event) -> None:
        self.canvas.focus_set()
        x, y = event.x, event.y
        for x1, y1, x2, y2, action in reversed(self._buttons):
            if x1 <= x <= x2 and y1 <= y <= y2:
                action()
                return

    def _on_motion(self, event: tk.Event) -> None:
        x, y = event.x, event.y
        hit = any(x1 <= x <= x2 and y1 <= y <= y2 for x1, y1, x2, y2, _ in self._buttons)
        try:
            self.canvas.configure(cursor="hand2" if hit else "")
        except tk.TclError:
            pass

    def _draw_lcd_base(self) -> None:
        c = self.canvas
        c.create_rectangle(
            SCREEN_X,
            SCREEN_Y,
            SCREEN_X + SCREEN_W,
            SCREEN_Y + SCREEN_H,
            fill=LCD,
            outline="",
            tags="lcd",
        )
        # LCD 的细边框和微弱反光
        c.create_rectangle(
            SCREEN_X,
            SCREEN_Y,
            SCREEN_X + SCREEN_W,
            SCREEN_Y + SCREEN_H,
            outline=LCD_MID,
            width=1,
            tags="lcd",
        )
        c.create_line(
            SCREEN_X + 10,
            SCREEN_Y + 3,
            SCREEN_X + SCREEN_W - 10,
            SCREEN_Y + 3,
            fill=LCD_HILITE,
            width=1,
            tags="lcd",
        )
        # 轻微的点阵纹理
        for yy in range(SCREEN_Y + 12, SCREEN_Y + SCREEN_H - 4, 12):
            c.create_line(
                SCREEN_X + 6,
                yy,
                SCREEN_X + SCREEN_W - 6,
                yy,
                fill=LCD_FAINT,
                stipple="gray75",
                tags="lcd",
            )

    def _draw_menu(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        c = self.canvas

        self._mono(
            x0 + SCREEN_W / 2,
            y0 + 18,
            "NOKIA 3310  ·  CLASSIC",
            7,
            LCD_MID,
            "bold",
        )

        # 标题两侧的小蛇装饰
        self._draw_deco_snake(x0 + 150, y0 + 48, 1)
        self._draw_deco_snake(x0 + 470, y0 + 48, -1)

        self._pixel_text("SNAKE", x0 + SCREEN_W / 2, y0 + 29, 6, LCD_DARKEST, "mt")
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 84,
            "诺基亚经典 · 贪吃蛇",
            11,
            LCD_DARK,
            "bold",
        )

        # 说明面板
        panel_x1, panel_y1 = x0 + 35, y0 + 94
        panel_x2, panel_y2 = x0 + 585, y0 + 286
        self._round_rect(
            panel_x1,
            panel_y1,
            panel_x2,
            panel_y2,
            8,
            fill=LCD_LIGHT,
            outline=LCD_DARKEST,
            width=2,
            tags="lcd",
        )
        c.create_rectangle(
            panel_x1 + 6,
            panel_y1 + 6,
            panel_x2 - 6,
            panel_y2 - 6,
            outline=LCD_FAINT,
            width=1,
            tags="lcd",
        )
        self._text(x0 + SCREEN_W / 2, y0 + 113, "游 玩 说 明", 11, LCD_DARKEST, "bold")

        lines = [
            ("●", "吃下果实变长，分数越高，蛇的速度越快。"),
            ("●", "撞到边框或自己的身体，本局立即结束。"),
            ("●", "方向键 / WASD 转向，不能直接 180° 掉头。"),
            ("●", "空格 / P 暂停　R 重开　Esc 返回说明"),
            ("★", "星星奖励 50 分，出现后要尽快吃掉。"),
        ]
        for index, (icon, text) in enumerate(lines):
            yy = y0 + 139 + index * 24
            self._text(x0 + 54, yy, icon, 8, LCD_MID, "bold")
            self._text(x0 + 72, yy, text, 9, LCD_DARKEST, anchor="w")

        self._text(
            x0 + SCREEN_W / 2,
            y0 + 266,
            f"M 音效：{'开' if self.snapshot.sound_on else '关'}（点击切换）",
            8,
            LCD_MID,
        )
        self._buttons.append((x0 + 200, y0 + 253, x0 + 560, y0 + 279, self._actions["toggle_sound"]))

        # 难度
        self._text(x0 + 103, y0 + 316, "难度", 9, LCD_DARK, "bold")
        self._text(x0 + 103, y0 + 333, "左右键切换", 7, LCD_MID)

        chip_w, chip_gap = 92, 12
        start_x = x0 + 164
        for i, key in enumerate(DIFFICULTY_ORDER):
            cx1 = start_x + i * (chip_w + chip_gap)
            cy1 = y0 + 300
            cx2, cy2 = cx1 + chip_w, cy1 + 33
            selected = self.snapshot.difficulty == key
            self._round_rect(
                cx1,
                cy1,
                cx2,
                cy2,
                8,
                fill=LCD_DARKEST if selected else "",
                outline=LCD_DARKEST,
                width=2,
                tags="lcd",
            )
            self._text(
                (cx1 + cx2) / 2,
                (cy1 + cy2) / 2,
                str(DIFFICULTIES[key].label),
                9,
                LCD if selected else LCD_DARKEST,
                "bold",
            )
            self._buttons.append(
                (cx1, cy1, cx2, cy2, lambda k=key: self._actions["set_difficulty"](k))
            )

        # 开始按钮
        self._button(
            x0 + 165,
            y0 + 346,
            x0 + 455,
            y0 + 394,
            "开始游戏",
            self._actions["start_game"],
            filled=True,
            font_size=13,
        )
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 411,
            "按 ENTER 或点击按钮开始",
            8,
            LCD_MID,
        )

        best = self.snapshot.scores.get(self.snapshot.difficulty, 0)
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 431,
            f"本难度最高分  {best:04d}",
            9,
            LCD_DARK,
            "bold",
        )
        self._mono(
            x0 + SCREEN_W / 2,
            y0 + 459,
            "CONNECTING PEOPLE",
            6,
            LCD_FAINT,
        )

    def _draw_deco_snake(self, x: float, y: float, direction: int) -> None:
        c = self.canvas
        block = 10
        for i in range(4):
            bx = x + direction * i * (block + 3)
            color = LCD_DARK if i % 2 == 0 else LCD_MID
            c.create_rectangle(
                bx,
                y,
                bx + block,
                y + block,
                fill=color,
                outline="",
                tags="lcd",
            )
        hx = x + direction * 4 * (block + 3)
        c.create_rectangle(
            hx,
            y,
            hx + block,
            y + block,
            fill=LCD_DARKEST,
            outline="",
            tags="lcd",
        )
        ex = hx + 3 if direction > 0 else hx + 4
        c.create_rectangle(
            ex,
            y + 3,
            ex + 3,
            y + 6,
            fill=LCD,
            outline="",
            tags="lcd",
        )

    def _draw_game(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        best = max(self.snapshot.scores.get(self.snapshot.difficulty, 0), self.snapshot.score)

        # 顶部状态栏
        self._pixel_text("SCORE", x0 + 31, y0 + 10, 2, LCD_DARKEST)
        self._pixel_text(f"{self.snapshot.score:04d}", x0 + 103, y0 + 10, 2, LCD_DARKEST)
        self._pixel_text("HIGH", x0 + 391, y0 + 10, 2, LCD_MID)
        self._pixel_text(f"{best:04d}", x0 + 442, y0 + 10, 2, LCD_DARK)
        self._pixel_text("LV", x0 + 538, y0 + 10, 2, LCD_MID)
        self._pixel_text(f"{self.snapshot.level:02d}", x0 + 568, y0 + 10, 2, LCD_DARKEST)

        # 游戏区域
        c = self.canvas
        c.create_rectangle(
            PLAY_X - 5,
            PLAY_Y - 5,
            PLAY_X + PLAY_W + 5,
            PLAY_Y + PLAY_H + 5,
            fill=LCD_DARKEST,
            outline="",
            tags="lcd",
        )
        c.create_rectangle(
            PLAY_X,
            PLAY_Y,
            PLAY_X + PLAY_W,
            PLAY_Y + PLAY_H,
            fill=LCD,
            outline=LCD_MID,
            width=1,
            tags="lcd",
        )

        # 点阵网格
        for gy in range(1, ROWS, 2):
            for gx in range(1, COLS, 2):
                px = PLAY_X + gx * CELL
                py = PLAY_Y + gy * CELL
                c.create_rectangle(
                    px,
                    py,
                    px + 1,
                    py + 1,
                    fill=LCD_FAINT,
                    outline="",
                    tags="lcd",
                )

        self._draw_food()
        self._draw_bonus()
        self._draw_snake()
        self._draw_footer()

        if self.snapshot.state == "countdown":
            self._draw_countdown()
        elif self.snapshot.state == "paused":
            self._draw_pause_overlay()
        elif self.snapshot.state == "gameover":
            self._draw_gameover_overlay()

    def _cell_rect(self, cell: tuple[int, int], inset: int = 0) -> tuple[int, int, int, int]:
        x, y = cell
        return (
            PLAY_X + x * CELL + inset,
            PLAY_Y + y * CELL + inset,
            PLAY_X + (x + 1) * CELL - inset,
            PLAY_Y + (y + 1) * CELL - inset,
        )

    def _draw_snake(self) -> None:
        c = self.canvas
        if not self.snapshot.snake:
            return
        for index, cell in enumerate(self.snapshot.snake):
            x1, y1, x2, y2 = self._cell_rect(cell, 3)
            if index == 0:
                x1 -= 1
                y1 -= 1
                x2 += 1
                y2 += 1
                fill = LCD_DARKEST
            else:
                fill = LCD_DARK if index % 2 == 0 else "#33402b"
            c.create_rectangle(x1, y1, x2, y2, fill=fill, outline="", tags="lcd")

        # 蛇头上的眼睛
        head = self.snapshot.snake[0]
        hx1, hy1, hx2, hy2 = self._cell_rect(head, 2)
        dx, dy = self.snapshot.direction
        if self.snapshot.state == "gameover":
            # 死亡时眼睛画成 X
            for ex, ey in ((hx1 + 5, hy1 + 6), (hx2 - 10, hy1 + 6)):
                c.create_line(
                    ex,
                    ey,
                    ex + 5,
                    ey + 5,
                    fill=LCD,
                    width=2,
                    tags="lcd",
                )
                c.create_line(
                    ex + 5,
                    ey,
                    ex,
                    ey + 5,
                    fill=LCD,
                    width=2,
                    tags="lcd",
                )
        else:
            if dx == 1:
                eyes = ((hx2 - 8, hy1 + 6), (hx2 - 8, hy2 - 10))
            elif dx == -1:
                eyes = ((hx1 + 5, hy1 + 6), (hx1 + 5, hy2 - 10))
            elif dy == -1:
                eyes = ((hx1 + 6, hy1 + 5), (hx2 - 10, hy1 + 5))
            else:
                eyes = ((hx1 + 6, hy2 - 8), (hx2 - 10, hy2 - 8))
            for ex, ey in eyes:
                c.create_rectangle(
                    ex,
                    ey,
                    ex + 4,
                    ey + 4,
                    fill=LCD,
                    outline="",
                    tags="lcd",
                )

    def _draw_food(self) -> None:
        if self.snapshot.food is None:
            return
        x1, y1, x2, y2 = self._cell_rect(self.snapshot.food)
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        pattern = (
            "00001000",
            "00011000",
            "01111110",
            "11111111",
            "11111111",
            "11111111",
            "01111110",
            "00111100",
        )
        scale = 3
        ox = cx - (8 * scale) // 2
        oy = cy - (8 * scale) // 2
        for row, bits in enumerate(pattern):
            for col, bit in enumerate(bits):
                if bit == "1":
                    self.canvas.create_rectangle(
                        ox + col * scale,
                        oy + row * scale,
                        ox + (col + 1) * scale,
                        oy + (row + 1) * scale,
                        fill=LCD_DARKEST,
                        outline="",
                        tags="lcd",
                    )
        # 果子的高光
        self.canvas.create_rectangle(
            ox + 3 * scale,
            oy + 4 * scale,
            ox + 4 * scale,
            oy + 5 * scale,
            fill=LCD_LIGHT,
            outline="",
            tags="lcd",
        )

    def _draw_bonus(self) -> None:
        if self.snapshot.bonus is None:
            return
        x1, y1, x2, y2 = self._cell_rect(self.snapshot.bonus)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        blink = int(time.monotonic() * 5) % 2 == 0
        color = LCD_DARKEST if blink else LCD_MID
        # 像素星星
        pattern = (
            "0001000",
            "0011100",
            "1111111",
            "0111110",
            "0011100",
            "0110110",
            "0100010",
        )
        scale = 3
        ox = cx - (7 * scale) / 2
        oy = cy - (7 * scale) / 2
        for row, bits in enumerate(pattern):
            for col, bit in enumerate(bits):
                if bit == "1":
                    self.canvas.create_rectangle(
                        ox + col * scale,
                        oy + row * scale,
                        ox + (col + 1) * scale,
                        oy + (row + 1) * scale,
                        fill=color,
                        outline="",
                        tags="lcd",
                    )

    def _draw_footer(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        if self.snapshot.toast:
            self._text(
                x0 + 30,
                y0 + 457,
                self.snapshot.toast,
                9,
                LCD_DARKEST,
                "bold",
                "w",
            )
        else:
            self._mono(
                x0 + 30,
                y0 + 457,
                "ARROWS / WASD  MOVE     SPACE  PAUSE     ESC  MENU",
                8,
                LCD_DARK,
                "normal",
                "w",
            )
        if self.snapshot.bonus is not None:
            self._text(
                x0 + 590,
                y0 + 457,
                f"★ {max(0, self.snapshot.bonus_ttl)}",
                8,
                LCD_DARK,
                "bold",
                "e",
            )

    def _overlay_panel(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self._round_rect(
            x1 + 4,
            y1 + 4,
            x2 + 4,
            y2 + 4,
            8,
            fill=LCD_MID,
            outline="",
            tags="lcd",
        )
        self._round_rect(
            x1,
            y1,
            x2,
            y2,
            8,
            fill=LCD_LIGHT,
            outline=LCD_DARKEST,
            width=3,
            tags="lcd",
        )
        self.canvas.create_rectangle(
            x1 + 7,
            y1 + 7,
            x2 - 7,
            y2 - 7,
            outline=LCD_FAINT,
            width=1,
            tags="lcd",
        )

    def _draw_countdown(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        self._overlay_panel(x0 + 190, y0 + 156, x0 + 430, y0 + 326)
        self._text(x0 + SCREEN_W / 2, y0 + 183, "准备", 10, LCD_MID, "bold")
        self._pixel_text(
            str(max(1, self.snapshot.countdown)),
            x0 + SCREEN_W / 2,
            y0 + 199,
            10,
            LCD_DARKEST,
            "mt",
        )
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 304,
            "方向键 / WASD 控制方向",
            8,
            LCD_DARK,
        )

    def _draw_pause_overlay(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        self._overlay_panel(x0 + 155, y0 + 170, x0 + 465, y0 + 320)
        self._pixel_text("PAUSED", x0 + SCREEN_W / 2, y0 + 192, 4, LCD_DARKEST, "mt")
        self._text(x0 + SCREEN_W / 2, y0 + 252, "游戏已暂停", 11, LCD_DARK, "bold")
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 282,
            "按 空格 继续  ·  Esc 返回说明",
            8,
            LCD_MID,
        )

    def _draw_gameover_overlay(self) -> None:
        x0, y0 = SCREEN_X, SCREEN_Y
        self._overlay_panel(x0 + 95, y0 + 138, x0 + 525, y0 + 390)
        self._pixel_text("GAME OVER", x0 + SCREEN_W / 2, y0 + 157, 3, LCD_DARKEST, "mt")
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 202,
            self.snapshot.death_reason,
            9,
            LCD_MID,
            "bold",
        )
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 232,
            f"本局得分    {self.snapshot.last_score:04d}",
            11,
            LCD_DARKEST,
            "bold",
        )
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 258,
            f"本难度最高分    {self.snapshot.scores.get(self.snapshot.difficulty, 0):04d}",
            8,
            LCD_DARK,
        )
        if self.snapshot.new_best:
            self._pixel_text("NEW BEST!", x0 + SCREEN_W / 2, y0 + 276, 2, LCD_DARKEST, "mt")
        self._button(
            x0 + 185,
            y0 + 306,
            x0 + 435,
            y0 + 349,
            "再来一局",
            self._actions["start_game"],
            filled=True,
            font_size=11,
        )
        self._text(
            x0 + SCREEN_W / 2,
            y0 + 369,
            "ENTER 重开   ·   ESC 返回说明",
            7,
            LCD_MID,
        )
