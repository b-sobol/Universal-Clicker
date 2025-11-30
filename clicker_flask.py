import os
import time
import threading
import json

import pyautogui
from flask import Flask, render_template, request, url_for

app = Flask(__name__)

# --- GLOBAL STATE ---
running = False
clicker_thread = None
screen_info = {"width": None, "height": None}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
PRESETS_DIR = os.path.join(BASE_DIR, "presets")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(PRESETS_DIR, exist_ok=True)

SCREENSHOT_FILE = os.path.join(STATIC_DIR, "screen.png")


def clicker(positions, loop_delay):
    """
    Background thread: performs clicks while `running` is True.
    positions = list of (x, y, delay_for_this_marker)
    """
    global running

    while running:
        for x, y, delay in positions:
            if not running:
                break
            pyautogui.click(x, y)
            time.sleep(delay)
        time.sleep(loop_delay)


def sanitize_preset_name(name: str) -> str:
    name = name.strip()
    safe = "".join(c for c in name if c.isalnum() or c in ("_", "-"))
    return safe


@app.route("/", methods=["GET", "POST"])
def index():
    global running, clicker_thread, screen_info

    message = ""
    has_screenshot = os.path.exists(SCREENSHOT_FILE)
    click_delay = "0.5"  # default delay used when creating new markers
    loop_delay = "2"
    preset_name = ""
    initial_markers_json = "[]"

    if request.method == "POST":
        action = request.form.get("action")
        click_delay = request.form.get("click_delay", click_delay)
        loop_delay = request.form.get("loop_delay", loop_delay)
        preset_name = request.form.get("preset_name", "")
        positions_json = request.form.get("positions_json", "[]")

        if action == "capture":
            img = pyautogui.screenshot()
            img.save(SCREENSHOT_FILE)
            screen_info["width"], screen_info["height"] = img.size
            has_screenshot = True
            message = f"Screenshot captured ({screen_info['width']}x{screen_info['height']})."
            initial_markers_json = positions_json

        elif action == "start":
            if running:
                message = "Clicker is already running."
            else:
                try:
                    click_delay_f = float(click_delay)
                    loop_delay_f = float(loop_delay)
                except ValueError:
                    message = "Invalid number for delays."
                    click_delay_f = 0.5
                    loop_delay_f = 2.0

                try:
                    markers = json.loads(positions_json)
                except json.JSONDecodeError:
                    markers = []

                if not has_screenshot or not screen_info["width"] or not screen_info["height"]:
                    message = "No screenshot info. Click 'Capture Screen' first."
                    markers = []

                positions = []
                for m in markers:
                    try:
                        rx = float(m["rx"])
                        ry = float(m["ry"])
                    except (KeyError, ValueError, TypeError):
                        continue

                    # per-marker delay; fallback to global click_delay if missing
                    try:
                        delay_val = float(m.get("delay", click_delay_f))
                        if delay_val < 0:
                            delay_val = click_delay_f
                    except Exception:
                        delay_val = click_delay_f

                    x = int(rx * screen_info["width"])
                    y = int(ry * screen_info["height"])
                    positions.append((x, y, delay_val))

                if positions:
                    running = True
                    clicker_thread = threading.Thread(
                        target=clicker,
                        args=(positions, loop_delay_f),
                        daemon=True,
                    )
                    clicker_thread.start()
                    message = f"Clicker started with {len(positions)} positions."
                else:
                    if not message:
                        message = "No valid markers/positions selected."

                initial_markers_json = positions_json

        elif action == "stop":
            if running:
                running = False
                message = "Stopping clicker..."
            else:
                message = "Clicker is not running."
            initial_markers_json = positions_json

        elif action == "save_preset":
            safe_name = sanitize_preset_name(preset_name)
            if not safe_name:
                message = "Enter a valid preset name before saving."
            else:
                path = os.path.join(PRESETS_DIR, safe_name + ".json")
                try:
                    markers = json.loads(positions_json)
                    clean_markers = []
                    for m in markers:
                        try:
                            rx = float(m["rx"])
                            ry = float(m["ry"])
                            delay_val = float(m.get("delay", click_delay))
                            clean_markers.append(
                                {"rx": rx, "ry": ry, "delay": delay_val}
                            )
                        except Exception:
                            continue
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(clean_markers, f)
                    message = f"Preset '{safe_name}' saved."
                except Exception as e:
                    message = f"Failed to save preset: {e}"
            initial_markers_json = positions_json

        elif action == "load_preset":
            safe_name = sanitize_preset_name(preset_name)
            if not safe_name:
                message = "Enter a valid preset name to load."
                initial_markers_json = "[]"
            else:
                path = os.path.join(PRESETS_DIR, safe_name + ".json")
                if not os.path.exists(path):
                    message = f"Preset '{safe_name}' not found."
                    initial_markers_json = "[]"
                else:
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            markers = json.load(f)
                        clean_markers = []
                        for m in markers:
                            try:
                                rx = float(m["rx"])
                                ry = float(m["ry"])
                                delay_val = float(m.get("delay", click_delay))
                                clean_markers.append(
                                    {"rx": rx, "ry": ry, "delay": delay_val}
                                )
                            except Exception:
                                continue
                        initial_markers_json = json.dumps(clean_markers)
                        message = f"Preset '{safe_name}' loaded."
                    except Exception as e:
                        message = f"Failed to load preset: {e}"
                        initial_markers_json = "[]"

        else:
            # unknown action – just keep current markers
            initial_markers_json = positions_json

    # GET or after POST processing
    screenshot_url = url_for("static", filename="screen.png") if has_screenshot else ""

    return render_template(
        "index.html",
        running=running,
        message=message,
        has_screenshot=has_screenshot,
        screenshot_url=screenshot_url,
        click_delay=click_delay,
        loop_delay=loop_delay,
        preset_name=preset_name,
        initial_markers_json=initial_markers_json,
    )


if __name__ == "__main__":
    print("Open http://0.0.0.0:5000 in your browser.")
    app.run(host="0.0.0.0", port=5000, debug=True)
