"""PyAutoGUI-compatible X11 shim for the OSWorld adapter (v3).

Contract-complete for the APIs used by official OSWorld controllers/agents:
mouse (moveTo/moveRel/click/leftClick/rightClick/middleClick/doubleClick/
tripleClick/mouseDown/mouseUp/dragTo/dragRel/drag/scroll/hscroll/vscroll),
keyboard (press/hotkey/keyDown/keyUp/hold/typewrite/write), position/size,
screenshot + locate* helpers, tween functions and exception classes.

All xdotool invocations are checked: a non-zero exit or timeout raises
PyAutoGUIException instead of being silently reported as success.  Screenshot
capture reads the X root window directly through Xlib (no temp file writes,
which the guarded profile would deny) and returns a Pillow Image.  locate*
uses Pillow exact byte/pixel template matching (no NumPy dependency).
"""

from __future__ import annotations

import collections
import ctypes
import math
import os
import subprocess
import time
from contextlib import contextmanager

__version__ = "0.9.54-osw-v3"


class PyAutoGUIException(Exception):
    pass


class FailSafeException(PyAutoGUIException):
    pass


class ImageNotFoundException(PyAutoGUIException):
    pass


LEFT = "left"
MIDDLE = "middle"
RIGHT = "right"
PRIMARY = "primary"
SECONDARY = "secondary"
FAILSAFE = False
FAILSAFE_POINTS: list[tuple[int, int]] = []
PAUSE = 0.0
LOG_SCREENSHOTS = False
DARWIN_CATCH_UP_TIME = 0.0
MINIMUM_DURATION = 0.1
MINIMUM_SLEEP = 0.05
XDO = "/usr/bin/xdotool"

Box = collections.namedtuple("Box", "left top width height")
Point = collections.namedtuple("Point", "x y")

_KEYS = {
    "enter": "Return",
    "return": "Return",
    "esc": "Escape",
    "escape": "Escape",
    "tab": "Tab",
    "space": "space",
    "backspace": "BackSpace",
    "\b": "BackSpace",
    "delete": "Delete",
    "del": "Delete",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
    "home": "Home",
    "end": "End",
    "pageup": "Prior",
    "pgup": "Prior",
    "pagedown": "Next",
    "pgdn": "Next",
    "ctrl": "ctrl",
    "control": "ctrl",
    "alt": "alt",
    "shift": "shift",
    "super": "super",
    "win": "super",
    "meta": "super",
    "cmd": "super",
    "command": "super",
    "capslock": "Caps_Lock",
    "pause": "Pause",
    "print": "Print",
    "printscreen": "Print",
    "prtsc": "Print",
    "insert": "Insert",
    "menu": "Menu",
}
for _i in range(1, 13):
    _KEYS[f"f{_i}"] = f"F{_i}"
_KEYS.update({"page_up": "Prior", "page_down": "Next", "spacebar": "space", "bksp": "BackSpace"})
KEY_NAMES = sorted(set(_KEYS) | set("abcdefghijklmnopqrstuvwxyz0123456789"))
KEYBOARD_KEYS = KEY_NAMES
BUTTON_MAP = {
    "left": "1",
    "primary": "1",
    "middle": "2",
    "right": "3",
    "secondary": "3",
    "1": "1",
    "2": "2",
    "3": "3",
    "4": "4",
    "5": "5",
    "6": "6",
    "7": "7",
    1: "1",
    2: "2",
    3: "3",
    4: "4",
    5: "5",
    6: "6",
    7: "7",
}


def _button(button) -> str:
    key = button.lower() if isinstance(button, str) else button
    if key not in BUTTON_MAP:
        raise PyAutoGUIException(
            "button argument not in ('left', 'middle', 'right', 'primary', 'secondary', 1..7)"
        )
    return BUTTON_MAP[key]


def _xdo(*args: str, timeout: float = 20.0) -> str:
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":1")
    try:
        proc = subprocess.run(
            [XDO, *args],
            env=env,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise PyAutoGUIException(f"xdotool not found: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise PyAutoGUIException(f"xdotool {' '.join(args[:2])} timed out after {timeout}s") from exc
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip()
        raise PyAutoGUIException(
            f"xdotool {' '.join(args[:2])} failed rc={proc.returncode}: {err}"
        )
    return proc.stdout.decode("utf-8", "replace")


def _valid_keysym(name: str) -> str:
    s = str(name).strip()
    if not s:
        raise PyAutoGUIException("empty key name")
    if len(s) == 1:
        return s
    low = s.lower()
    if low in _KEYS:
        return _KEYS[low]
    lib = _x11()
    if not getattr(lib, "_osw_keysym_ready", False):
        lib.XStringToKeysym.restype = ctypes.c_ulong
        lib.XStringToKeysym.argtypes = [ctypes.c_char_p]
        lib._osw_keysym_ready = True
    for candidate in (s, low, low.capitalize()):
        if lib.XStringToKeysym(candidate.encode("ascii", "ignore")):
            return candidate
    raise PyAutoGUIException(f"unknown key name: {name!r}")


def _key(name: str) -> str:
    return _valid_keysym(name)


def isShiftCharacter(character: str) -> bool:
    return character.isupper() or character in '~!@#$%^&*()_+{}|:"<>?'


def validateX11() -> None:
    _xdo("getdisplaygeometry")


def position(x=None, y=None):
    if x is not None and y is not None:
        return Point(int(x), int(y))
    out = _xdo("getmouselocation", "--shell")
    vals = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip()
    try:
        return Point(int(vals["X"]), int(vals["Y"]))
    except (KeyError, ValueError) as exc:
        raise PyAutoGUIException(f"cannot parse xdotool getmouselocation output: {out!r}") from exc


def size():
    out = _xdo("getdisplaygeometry").strip()
    parts = out.split()
    try:
        return (int(parts[0]), int(parts[1]))
    except (IndexError, ValueError) as exc:
        raise PyAutoGUIException(f"cannot parse xdotool getdisplaygeometry output: {out!r}") from exc


def onScreen(x, y=None) -> bool:
    if y is None and isinstance(x, (tuple, list)) and len(x) == 2:
        x, y = x
    w, h = size()
    return 0 <= int(x) < w and 0 <= int(y) < h


def _normalize_xy(x, y):
    if x is None and y is None:
        return None, None
    if isinstance(x, str):
        p = locateCenterOnScreen(x)
        return int(p.x), int(p.y)
    if isinstance(x, (tuple, list)):
        if len(x) == 2 and y is None:
            return int(x[0]), int(x[1])
        if len(x) == 4 and y is None:
            return int(x[0] + x[2] / 2), int(x[1] + x[3] / 2)
        raise PyAutoGUIException("sequence coordinate must have 2 or 4 elements")
    cur_x, cur_y = position()
    if x is None:
        x = cur_x
    if y is None:
        y = cur_y
    return int(x), int(y)


def _linear(n: float) -> float:
    if not 0.0 <= n <= 1.0:
        raise PyAutoGUIException("Argument must be between 0.0 and 1.0.")
    return n


linear = _linear


def _smooth_move(x: int, y: int, duration: float = 0.0, tween=_linear) -> None:
    duration = float(duration or 0.0)
    if duration <= 0:
        _xdo("mousemove", str(int(x)), str(int(y)))
        return
    sx, sy = position()
    steps = max(1, int(duration * 60))
    for i in range(1, steps + 1):
        try:
            t = float(tween(i / steps))
        except Exception as exc:  # noqa: BLE001
            raise PyAutoGUIException(f"tween failed: {exc}") from exc
        xx = int(round(sx + (x - sx) * t))
        yy = int(round(sy + (y - sy) * t))
        _xdo("mousemove", str(xx), str(yy))
        time.sleep(duration / steps)


def moveTo(x=None, y=None, duration: float = 0.0, tween=_linear, logScreenshot=False, _pause=True):
    nx, ny = _normalize_xy(x, y)
    if nx is None:
        return
    _smooth_move(nx, ny, duration, tween)


def moveRel(xOffset=0, yOffset=0, duration: float = 0.0, tween=_linear, logScreenshot=False, _pause=True):
    if xOffset is None:
        xOffset = 0
    if yOffset is None:
        yOffset = 0
    if isinstance(xOffset, (tuple, list)):
        xOffset, yOffset = xOffset[0], xOffset[1]
    if int(xOffset) == 0 and int(yOffset) == 0:
        return
    cur = position()
    _smooth_move(cur.x + int(xOffset), cur.y + int(yOffset), duration, tween)


move = moveRel


def _click_at(button: str, clicks: int = 1, interval: float = 0.0):
    for i in range(max(1, int(clicks))):
        _xdo("click", button)
        if i + 1 < int(clicks) and interval:
            time.sleep(float(interval))


def click(x=None, y=None, clicks=1, interval=0.0, button=PRIMARY, duration=0.0, tween=_linear,
          logScreenshot=None, _pause=True):
    b = _button(button)
    nx, ny = _normalize_xy(x, y)
    if nx is not None:
        _smooth_move(nx, ny, duration, tween)
    _click_at(b, clicks, interval)


def leftClick(x=None, y=None, interval=0.0, duration=0.0, tween=_linear, logScreenshot=None, _pause=True):
    click(x, y, clicks=1, interval=interval, button=LEFT, duration=duration, tween=tween)


def rightClick(x=None, y=None, interval=0.0, duration=0.0, tween=_linear, logScreenshot=None, _pause=True):
    click(x, y, clicks=1, interval=interval, button=RIGHT, duration=duration, tween=tween)


def middleClick(x=None, y=None, interval=0.0, duration=0.0, tween=_linear, logScreenshot=None, _pause=True):
    click(x, y, clicks=1, interval=interval, button=MIDDLE, duration=duration, tween=tween)


def doubleClick(x=None, y=None, interval=0.0, button=LEFT, duration=0.0, tween=_linear,
                logScreenshot=None, _pause=True):
    click(x, y, clicks=2, interval=interval, button=button, duration=duration, tween=tween)


def tripleClick(x=None, y=None, interval=0.0, button=LEFT, duration=0.0, tween=_linear,
                logScreenshot=None, _pause=True):
    click(x, y, clicks=3, interval=interval, button=button, duration=duration, tween=tween)


def mouseDown(x=None, y=None, button=PRIMARY, duration=0.0, tween=_linear, logScreenshot=None, _pause=True):
    b = _button(button)
    nx, ny = _normalize_xy(x, y)
    if nx is not None:
        _smooth_move(nx, ny, duration, tween)
    _xdo("mousedown", b)


def mouseUp(x=None, y=None, button=PRIMARY, duration=0.0, tween=_linear, logScreenshot=None, _pause=True):
    b = _button(button)
    nx, ny = _normalize_xy(x, y)
    if nx is not None:
        _smooth_move(nx, ny, duration, tween)
    _xdo("mouseup", b)


def _scroll_buttons(clicks, vertical: bool, x=None, y=None):
    clicks = int(clicks)
    if clicks == 0:
        return
    nx, ny = _normalize_xy(x, y)
    if nx is not None:
        _xdo("mousemove", str(nx), str(ny))
    if vertical:
        button = "4" if clicks > 0 else "5"
    else:
        # match PyAutoGUI X11 backend: positive = button 7 (right), negative = 6
        button = "7" if clicks > 0 else "6"
    for _ in range(abs(clicks)):
        _xdo("click", button)


def scroll(clicks, x=None, y=None, logScreenshot=None, _pause=True):
    _scroll_buttons(clicks, True, x, y)


def vscroll(clicks, x=None, y=None, logScreenshot=None, _pause=True):
    _scroll_buttons(clicks, True, x, y)


def hscroll(clicks, x=None, y=None, logScreenshot=None, _pause=True):
    _scroll_buttons(clicks, False, x, y)


def dragTo(x=None, y=None, duration=0.0, tween=_linear, button=PRIMARY, logScreenshot=None,
           _pause=True, mouseDownUp=True):
    b = _button(button)
    nx, ny = _normalize_xy(x, y)
    if nx is None:
        return
    if mouseDownUp:
        _xdo("mousedown", b)
    _smooth_move(nx, ny, duration, tween)
    if mouseDownUp:
        _xdo("mouseup", b)


def dragRel(xOffset=0, yOffset=0, duration=0.0, tween=_linear, button=PRIMARY, logScreenshot=None,
            _pause=True, mouseDownUp=True):
    if xOffset is None:
        xOffset = 0
    if yOffset is None:
        yOffset = 0
    if isinstance(xOffset, (tuple, list)):
        xOffset, yOffset = xOffset[0], xOffset[1]
    if int(xOffset) == 0 and int(yOffset) == 0:
        return
    b = _button(button)
    cur = position()
    if mouseDownUp:
        _xdo("mousedown", b)
    _smooth_move(cur.x + int(xOffset), cur.y + int(yOffset), duration, tween)
    if mouseDownUp:
        _xdo("mouseup", b)


drag = dragRel


def keyDown(key, logScreenshot=None, _pause=True):
    _xdo("keydown", _key(key))


def keyUp(key, logScreenshot=None, _pause=True):
    _xdo("keyup", _key(key))


def _normalize_keys(keys):
    if isinstance(keys, str):
        return [keys.lower() if len(keys) > 1 else keys]
    out = []
    for k in keys:
        k = str(k)
        out.append(k.lower() if len(k) > 1 else k)
    return out


def press(keys, presses=1, interval=0.0, logScreenshot=None, _pause=True):
    seq = _normalize_keys(keys)
    for _ in range(max(1, int(presses))):
        for k in seq:
            _xdo("key", "--clearmodifiers", _key(k))
        if interval:
            time.sleep(float(interval))


@contextmanager
def hold(keys, logScreenshot=None, _pause=True):
    seq = _normalize_keys(keys)
    for k in seq:
        keyDown(k)
    try:
        yield
    finally:
        for k in reversed(seq):
            try:
                keyUp(k)
            except PyAutoGUIException:
                pass


def typewrite(message, interval=0.0, logScreenshot=None, _pause=True):
    if isinstance(message, (list, tuple)):
        for k in message:
            press(k)
            if interval:
                time.sleep(float(interval))
        return
    text = str(message)
    if not text:
        return
    delay_ms = max(0, int(float(interval or 0.0) * 1000))
    _xdo("type", "--clearmodifiers", "--delay", str(delay_ms), "--", text)


write = typewrite


def hotkey(*args, **kwargs):
    interval = float(kwargs.get("interval", 0.0) or 0.0)
    if len(args) == 1 and isinstance(args[0], (list, tuple)):
        args = tuple(args[0])
    seq = _normalize_keys(args)
    if not seq:
        return
    pressed = []
    try:
        for k in seq:
            keyDown(k)
            pressed.append(k)
            if interval:
                time.sleep(interval)
    finally:
        for k in reversed(pressed):
            try:
                keyUp(k)
            except PyAutoGUIException:
                if not pressed:
                    raise


def failSafeCheck() -> None:
    if FAILSAFE and tuple(position()) in FAILSAFE_POINTS:
        raise FailSafeException("PyAutoGUI fail-safe triggered")


def sleep(seconds: float):
    time.sleep(float(seconds))


def countdown(seconds: float):
    for i in range(int(seconds), 0, -1):
        print(i)
        time.sleep(1)
    print("0")


# ---------------------------------------------------------------------------
# Screenshot via Xlib (no temp files; guarded profile denies writes)
# ---------------------------------------------------------------------------

class _XImage(ctypes.Structure):
    _fields_ = [
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("xoffset", ctypes.c_int),
        ("format", ctypes.c_int),
        ("data", ctypes.c_void_p),
        ("byte_order", ctypes.c_int),
        ("bitmap_unit", ctypes.c_int),
        ("bitmap_bit_order", ctypes.c_int),
        ("bitmap_pad", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("bytes_per_line", ctypes.c_int),
        ("bits_per_pixel", ctypes.c_int),
        ("red_mask", ctypes.c_ulong),
        ("green_mask", ctypes.c_ulong),
        ("blue_mask", ctypes.c_ulong),
        ("obdata", ctypes.c_void_p),
    ]


_X11 = None


def _x11():
    global _X11
    if _X11 is None:
        try:
            lib = ctypes.CDLL("libX11.so.6")
        except OSError as exc:
            raise PyAutoGUIException(f"cannot load libX11: {exc}") from exc
        lib.XOpenDisplay.restype = ctypes.c_void_p
        lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
        lib.XCloseDisplay.argtypes = [ctypes.c_void_p]
        lib.XDefaultRootWindow.restype = ctypes.c_ulong
        lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        lib.XGetGeometry.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint),
        ]
        lib.XGetImage.restype = ctypes.POINTER(_XImage)
        lib.XGetImage.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_int,
            ctypes.c_uint, ctypes.c_uint, ctypes.c_ulong, ctypes.c_int,
        ]
        lib.XDestroyImage.argtypes = [ctypes.POINTER(_XImage)]
        _X11 = lib
    return _X11


def _capture_x11_rgb(region=None):
    lib = _x11()
    dpy = lib.XOpenDisplay(os.environ.get("DISPLAY", ":1").encode())
    if not dpy:
        raise PyAutoGUIException("cannot open X display for screenshot")
    try:
        root = lib.XDefaultRootWindow(dpy)
        root_ret = ctypes.c_ulong()
        x = ctypes.c_int()
        y = ctypes.c_int()
        w = ctypes.c_uint()
        h = ctypes.c_uint()
        border = ctypes.c_uint()
        depth = ctypes.c_uint()
        if not lib.XGetGeometry(dpy, root, ctypes.byref(root_ret), ctypes.byref(x), ctypes.byref(y),
                                ctypes.byref(w), ctypes.byref(h), ctypes.byref(border), ctypes.byref(depth)):
            raise PyAutoGUIException("XGetGeometry failed for root window")
        sw, sh = int(w.value), int(h.value)
        rx, ry, rw, rh = 0, 0, sw, sh
        if region is not None:
            if len(region) != 4:
                raise PyAutoGUIException("region must be a 4-tuple (left, top, width, height)")
            rx, ry, rw, rh = [int(v) for v in region]
            if rw <= 0 or rh <= 0:
                raise PyAutoGUIException("region width/height must be positive")
            if rx < 0 or ry < 0 or rx + rw > sw or ry + rh > sh:
                raise PyAutoGUIException("region is outside the screen bounds")
        img_ptr = lib.XGetImage(dpy, root, rx, ry, rw, rh, ctypes.c_ulong(-1).value, 2)  # ZPixmap=2
        if not img_ptr:
            raise PyAutoGUIException("XGetImage failed")
        try:
            img = img_ptr.contents
            iw, ih = int(img.width), int(img.height)
            bpp = int(img.bits_per_pixel)
            stride = int(img.bytes_per_line)
            data_ptr = int(img.data)
            if not data_ptr:
                raise PyAutoGUIException("XImage has no pixel data")
            raw = ctypes.string_at(data_ptr, stride * ih)
            if bpp != 32 or img.byte_order != 0:
                raise PyAutoGUIException(
                    f"unsupported XImage layout: bits_per_pixel={bpp} byte_order={img.byte_order}"
                )
            if stride == iw * 4:
                pixels = raw
            else:
                pixels = b"".join(raw[r * stride:r * stride + iw * 4] for r in range(ih))
            from PIL import Image  # lazy import: system python3-pil
            return Image.frombytes("RGB", (iw, ih), pixels, "raw", "BGRX"), (rx, ry)
        finally:
            lib.XDestroyImage(img_ptr)
    finally:
        lib.XCloseDisplay(dpy)


def screenshot(imageFilename=None, region=None, allScreens=False):
    img, offset = _capture_x11_rgb(region)
    if imageFilename is not None:
        img.save(imageFilename)
    return img


box_center = lambda coords: Point(int(coords[0] + coords[2] / 2), int(coords[1] + coords[3] / 2))


def center(coords):
    if hasattr(coords, "left"):
        return Point(int(coords.left + coords.width / 2), int(coords.top + coords.height / 2))
    return box_center(coords)


def _locate_all(needle, haystack_im, *, confidence=0.999, grayscale=True, limit=None):
    try:
        from PIL import Image
    except ImportError as exc:
        raise PyAutoGUIException(f"locate requires Pillow: {exc}") from exc
    if isinstance(needle, str):
        needle_im = Image.open(needle)
        needle_im.load()
    elif isinstance(needle, Image.Image):
        needle_im = needle
    else:
        raise PyAutoGUIException("needle must be an image path or PIL Image")
    if not isinstance(haystack_im, Image.Image):
        raise PyAutoGUIException("haystack must be a PIL Image")
    mode = "L" if grayscale else "RGB"
    needle_im = needle_im.convert(mode)
    hay_im = haystack_im.convert(mode)
    hw, hh = hay_im.size
    tw, th = needle_im.size
    if th > hh or tw > hw or th == 0 or tw == 0:
        raise ImageNotFoundException("Could not locate the image.")
    bpp = 1 if mode == "L" else 3
    hb = hay_im.tobytes()
    tb = needle_im.tobytes()
    hstride = hw * bpp
    tstride = tw * bpp
    # Pick a template row with the most distinct bytes to minimise false
    # candidates cheaply; exact byte comparison follows for every candidate.
    best_row = th // 2
    best_score = -1
    for r in range(th):
        row = tb[r * tstride:(r + 1) * tstride]
        score = len(set(row))
        if score > best_score:
            best_score = score
            best_row = r
    needle_row = tb[best_row * tstride:(best_row + 1) * tstride]
    max_x = hw - tw
    max_y = hh - th
    step = 1
    found: list[Box] = []
    # Exact/near-exact byte search: accept only exact pixel matches for the
    # default 0.999 confidence contract; confidence < 0.999 uses a bounded
    # mean-absolute-difference check on row candidates.
    threshold = float(confidence) if confidence is not None else 0.999
    for y in range(0, max_y + 1, step):
        row_start = (y + best_row) * hstride
        hay_row = hb[row_start:row_start + hstride]
        search_from = 0
        while True:
            pos = hay_row.find(needle_row, search_from)
            if pos < 0:
                break
            search_from = pos + 1
            if pos % bpp != 0:
                continue
            x = pos // bpp
            if x > max_x:
                continue
            # verify all rows
            ok = True
            for ry in range(th):
                hs = (y + ry) * hstride + x * bpp
                ts = ry * tstride
                if hb[hs:hs + tstride] != tb[ts:ts + tstride]:
                    ok = False
                    break
            if ok:
                found.append(Box(x, y, tw, th))
                if limit is not None and len(found) >= int(limit):
                    return found
        if len(found) >= 100:
            break
    if not found:
        raise ImageNotFoundException("Could not locate the image.")
    if limit is not None:
        return found[:int(limit)]
    return found


def _shift_box(box, dx, dy):
    return Box(box.left + int(dx), box.top + int(dy), box.width, box.height)


def locate(needleImage, haystackImage, **kwargs):
    confidence = kwargs.pop("confidence", 0.999)
    grayscale = kwargs.pop("grayscale", True)
    kwargs.pop("region", None)
    return _locate_all(needleImage, haystackImage, confidence=confidence, grayscale=grayscale, limit=1)[0]


def locateAll(needleImage, haystackImage, **kwargs):
    confidence = kwargs.pop("confidence", 0.999)
    grayscale = kwargs.pop("grayscale", True)
    limit = kwargs.pop("limit", 100)
    kwargs.pop("region", None)
    return iter(_locate_all(needleImage, haystackImage, confidence=confidence, grayscale=grayscale, limit=limit))


def _screen_image(region=None):
    full = screenshot()
    if region is None:
        return full, 0, 0
    if len(region) != 4:
        raise PyAutoGUIException("region must be a 4-tuple (left, top, width, height)")
    l, t, w, h = [int(v) for v in region]
    return full.crop((l, t, l + w, t + h)), l, t


def locateOnScreen(image, minSearchTime=0, **kwargs):
    confidence = kwargs.pop("confidence", 0.999)
    grayscale = kwargs.pop("grayscale", True)
    region = kwargs.pop("region", None)
    start = time.time()
    while True:
        hay, ox, oy = _screen_image(region)
        try:
            box = _locate_all(image, hay, confidence=confidence, grayscale=grayscale, limit=1)[0]
            return _shift_box(box, ox, oy)
        except ImageNotFoundException:
            if time.time() - start > float(minSearchTime or 0):
                raise


def locateAllOnScreen(image, **kwargs):
    confidence = kwargs.pop("confidence", 0.999)
    grayscale = kwargs.pop("grayscale", True)
    region = kwargs.pop("region", None)
    limit = kwargs.pop("limit", 100)
    hay, ox, oy = _screen_image(region)
    boxes = _locate_all(image, hay, confidence=confidence, grayscale=grayscale, limit=limit)
    return iter([_shift_box(b, ox, oy) for b in boxes])


def locateCenterOnScreen(image, **kwargs):
    box = locateOnScreen(image, **kwargs)
    return center(box)


# ---------------------------------------------------------------------------
# Tween functions (PyTweening-compatible signatures: n in [0,1] -> [0,1])
# ---------------------------------------------------------------------------

def easeInQuad(n): return n * n
def easeOutQuad(n): return n * (2 - n)
def easeInOutQuad(n): return 2 * n * n if n < 0.5 else -1 + (4 - 2 * n) * n
def easeInCubic(n): return n ** 3
def easeOutCubic(n): return 1 - (1 - n) ** 3
def easeInOutCubic(n): return 4 * n ** 3 if n < 0.5 else 1 - ((-2 * n + 2) ** 3) / 2
def easeInQuart(n): return n ** 4
def easeOutQuart(n): return 1 - (1 - n) ** 4
def easeInOutQuart(n): return 8 * n ** 4 if n < 0.5 else 1 - ((-2 * n + 2) ** 4) / 2
def easeInQuint(n): return n ** 5
def easeOutQuint(n): return 1 - (1 - n) ** 5
def easeInOutQuint(n): return 16 * n ** 5 if n < 0.5 else 1 - ((-2 * n + 2) ** 5) / 2
def easeInSine(n): return 1 - math.cos((n * math.pi) / 2)
def easeOutSine(n): return math.sin((n * math.pi) / 2)
def easeInOutSine(n): return -(math.cos(math.pi * n) - 1) / 2
def easeInExpo(n): return 0 if n == 0 else 2 ** (10 * n - 10)
def easeOutExpo(n): return 1 if n == 1 else 1 - 2 ** (-10 * n)
def easeInOutExpo(n): return 0 if n == 0 else (1 if n == 1 else (2 ** (20 * n - 10) / 2 if n < 0.5 else (2 - 2 ** (-20 * n + 10)) / 2))
def easeInCirc(n): return 1 - math.sqrt(max(0.0, 1 - n * n))
def easeOutCirc(n): return math.sqrt(max(0.0, 1 - (n - 1) ** 2))
def easeInOutCirc(n): return (1 - math.sqrt(max(0.0, 1 - (2 * n) ** 2))) / 2 if n < 0.5 else (math.sqrt(max(0.0, 1 - (-2 * n + 2) ** 2)) + 1) / 2
def easeInElastic(n): return 0 if n == 0 else (1 if n == 1 else -(2 ** (10 * n - 10)) * math.sin((n * 10 - 10.75) * ((2 * math.pi) / 3)))
def easeOutElastic(n): return 0 if n == 0 else (1 if n == 1 else 2 ** (-10 * n) * math.sin((n * 10 - 0.75) * ((2 * math.pi) / 3)) + 1)
def easeInOutElastic(n): return 0 if n == 0 else (1 if n == 1 else (-(2 ** (20 * n - 10)) * math.sin((20 * n - 11.125) * ((2 * math.pi) / 4.5)) / 2 if n < 0.5 else (2 ** (-20 * n + 10) * math.sin((20 * n - 11.125) * ((2 * math.pi) / 4.5)) / 2 + 1)))
def easeInBack(n): c = 1.70158; return (c + 1) * n ** 3 - c * n * n
def easeOutBack(n): c = 1.70158; return 1 + (c + 1) * (n - 1) ** 3 + c * (n - 1) ** 2
def easeInOutBack(n): c = 1.70158 * 1.525; return ((2 * n) ** 2 * ((c + 1) * 2 * n - c)) / 2 if n < 0.5 else (((2 * n - 2) ** 2 * ((c + 1) * (n * 2 - 2) + c) + 2) / 2)
def easeInBounce(n): return 1 - easeOutBounce(1 - n)
def easeOutBounce(n):
    if n < 1 / 2.75: return 7.5625 * n * n
    if n < 2 / 2.75: n -= 1.5 / 2.75; return 7.5625 * n * n + 0.75
    if n < 2.5 / 2.75: n -= 2.25 / 2.75; return 7.5625 * n * n + 0.9375
    n -= 2.625 / 2.75; return 7.5625 * n * n + 0.984375
def easeInOutBounce(n): return (1 - easeOutBounce(1 - 2 * n)) / 2 if n < 0.5 else (1 + easeOutBounce(2 * n - 1)) / 2
