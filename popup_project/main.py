import json
from pathlib import Path
import tkinter as tk
import ctypes
try:
    import winsound
except ImportError:
    winsound = None


DEFAULT_POPUP_COUNT = 20
DEFAULT_POPUP_INTERVAL_SECONDS = 0.2
DEFAULT_ENABLE_SOUND = True
CONFIG_FILE = Path(__file__).with_name("config.json")


def get_work_area(root: tk.Tk) -> tuple[int, int, int, int]:
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    windll = getattr(ctypes, "windll", None)
    if windll is None:
        return 0, 0, screen_width, screen_height

    try:
        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        SPI_GETWORKAREA = 0x0030
        rect = RECT()
        result = windll.user32.SystemParametersInfoW(
            SPI_GETWORKAREA,
            0,
            ctypes.byref(rect),
            0,
        )
        if result:
            return rect.left, rect.top, rect.right, rect.bottom
    except (AttributeError, OSError):
        pass

    return 0, 0, screen_width, screen_height


def load_config() -> tuple[int, float, bool]:
    if not CONFIG_FILE.exists():
        return DEFAULT_POPUP_COUNT, DEFAULT_POPUP_INTERVAL_SECONDS, DEFAULT_ENABLE_SOUND

    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return DEFAULT_POPUP_COUNT, DEFAULT_POPUP_INTERVAL_SECONDS, DEFAULT_ENABLE_SOUND

    popup_count = data.get("popup_count", DEFAULT_POPUP_COUNT)
    if not (isinstance(popup_count, int) and popup_count > 0):
        popup_count = DEFAULT_POPUP_COUNT

    popup_interval_seconds = data.get(
        "popup_interval_seconds",
        DEFAULT_POPUP_INTERVAL_SECONDS,
    )
    if not (
        isinstance(popup_interval_seconds, (int, float))
        and popup_interval_seconds > 0
    ):
        popup_interval_seconds = DEFAULT_POPUP_INTERVAL_SECONDS

    enable_sound = data.get("enable_sound", DEFAULT_ENABLE_SOUND)
    if not isinstance(enable_sound, bool):
        enable_sound = DEFAULT_ENABLE_SOUND

    return popup_count, float(popup_interval_seconds), enable_sound


def play_sound(root: tk.Tk, enable_sound: bool) -> None:
    if not enable_sound:
        return

    if winsound is not None:
        try:
            winsound.Beep(950, 120)
            winsound.Beep(1250, 120)
            return
        except RuntimeError:
            pass

    try:
        root.bell()
        root.after(80, root.bell)
    except tk.TclError:
        return


def create_single_popup(root: tk.Tk, index: int) -> None:
    popup_width = 240
    popup_height = 170
    offset_x = 28
    offset_y = 28

    work_left, work_top, work_right, work_bottom = get_work_area(root)
    start_x = work_left + 40
    start_y = work_top + 40
    max_x = max(start_x, work_right - popup_width)
    max_y = max(start_y, work_bottom - popup_height)

    x = start_x + index * offset_x
    y = start_y + index * offset_y

    if x > max_x:
        x = start_x + ((x - start_x) % (max_x - start_x + 1))
    if y > max_y:
        y = start_y + ((y - start_y) % (max_y - start_y + 1))

    window = tk.Toplevel(root)
    window.title(f"Popup {index + 1}")
    window.geometry(f"{popup_width}x{popup_height}+{x}+{y}")

    skull_label = tk.Label(
        window,
        text="☠",
        font=("Segoe UI Symbol", 34),
        pady=4,
    )
    skull_label.pack()

    label = tk.Label(
        window,
        text=f"这是第 {index + 1} 个弹窗",
        font=("Segoe UI", 12),
        pady=8,
    )
    label.pack()

    close_button = tk.Button(window, text="关闭", command=window.destroy, width=10)
    close_button.pack(pady=8)


def schedule_popups(
    root: tk.Tk,
    popup_count: int,
    popup_interval_seconds: float,
    enable_sound: bool,
    index: int = 0,
) -> None:
    if index >= popup_count:
        return

    create_single_popup(root, index)
    play_sound(root, enable_sound)
    delay_ms = max(1, int(popup_interval_seconds * 1000))
    root.after(
        delay_ms,
        lambda: schedule_popups(
            root,
            popup_count,
            popup_interval_seconds,
            enable_sound,
            index + 1,
        ),
    )


def main() -> None:
    popup_count, popup_interval_seconds, enable_sound = load_config()

    root = tk.Tk()
    root.title("Popup Launcher")
    root.geometry("360x165+40+40")

    info = tk.Label(
        root,
        text=(
            f"将自动打开 {popup_count} 个弹窗\n"
            f"间隔 {popup_interval_seconds:.2f} 秒\n"
            f"音效 {'开启' if enable_sound else '关闭'}\n"
            "修改 config.json 可调整数量, 间隔, 音效"
        ),
        justify="center",
        font=("Segoe UI", 10),
        pady=8,
    )
    info.pack()

    exit_button = tk.Button(root, text="退出程序", command=root.destroy, width=12)
    exit_button.pack(pady=4)

    schedule_popups(root, popup_count, popup_interval_seconds, enable_sound)
    root.mainloop()


if __name__ == "__main__":
    main()
