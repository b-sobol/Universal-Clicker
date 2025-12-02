import os
import time
import random

import pyautogui

# --- SETTINGS ---

# Base delay after each successful click (seconds)
BASE_DELAY_BETWEEN_CLICKS = 0.5

# Extra delay between full loops over all images (seconds)
LOOP_DELAY = 1000

# Jitter to avoid robotic clicking (seconds and pixels)
TIME_JITTER = 0.1       # +/- seconds
COORD_JITTER = 3        # +/- pixels

# How close the match must be (requires opencv-python installed)
CONFIDENCE = 0.85

# --- IMAGE DEFINITIONS (IN ORDER) ---

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_TEMPLATES = [
    {
        "name": "Farm assistant",
        "path": os.path.join(BASE_DIR, r"targets\farm_assistent.png"),
    },
    {
        "name": "Script",
        "path": os.path.join(BASE_DIR, r"targets\script.png"),
    },
    {
        "name": "B",
        "path": os.path.join(BASE_DIR, r"targets\B.png"),
    },
]

# --- HELPER FUNCTIONS ---


def jitter(value: float, amount: float) -> float:
    """Return value ± amount (uniform)."""
    if amount <= 0:
        return value
    return value + random.uniform(-amount, amount)


def find_and_click(image_path: str, name: str) -> bool:
    """
    Try to locate `image_path` on the screen.
    If found, click its center (with jitter) and return True.
    Otherwise return False.
    """
    try:
        # region = box(left, top, width, height) can be added if you want to limit search area
        location = pyautogui.locateOnScreen(image_path, confidence=CONFIDENCE)
    except Exception as e:
        print(f"[ERROR] While searching for '{name}': {e}")
        return False

    if not location:
        print(f"[MISS] {name} not found.")
        return False

    # get the center of the matched region
    center_x, center_y = pyautogui.center(location)

    # add small random jitter to avoid always the exact same pixel
    jx = int(center_x + random.uniform(-COORD_JITTER, COORD_JITTER))
    jy = int(center_y + random.uniform(-COORD_JITTER, COORD_JITTER))

    print(f"[HIT] Clicking {name} at ({jx}, {jy})")
    pyautogui.click(jx, jy)

    # wait a bit after clicking this image
    delay = jitter(BASE_DELAY_BETWEEN_CLICKS, TIME_JITTER)
    if delay > 0:
        time.sleep(delay)

    return True


def main():
    print("Starting image clicker.")
    print("Order: Farm assistant → Script → B.")
    print("Press Ctrl+C in the terminal to stop.")

    # Optional: Fail fast if any file is missing
    for img in IMAGE_TEMPLATES:
        if not os.path.exists(img["path"]):
            raise FileNotFoundError(f"Image file not found: {img['path']}")

    # Main loop
    while True:
        
        find_and_click(IMAGE_TEMPLATES[0]["path"], IMAGE_TEMPLATES[0]["name"])
        find_and_click(IMAGE_TEMPLATES[1]["path"], IMAGE_TEMPLATES[1]["name"])
        
        for i in range(35):  # Click "B" 35 times
            find_and_click(IMAGE_TEMPLATES[2]["path"], IMAGE_TEMPLATES[2]["name"])




        # After one full pass (Farm assistant, Script, B)
        # wait a bit before starting over
        loop_sleep = max(0.0, jitter(LOOP_DELAY, TIME_JITTER))
        if loop_sleep > 0:
            time.sleep(loop_sleep)


if __name__ == "__main__":
    main()