import os
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
import random
import subprocess
import time
import cv2
import numpy as np
from utils.adb import adb_cmd


class CookieRunBot:

  # ==========================================
  # 1. SCREEN & OPENCV FUNCTIONS
  # ==========================================
  def __init__(self, device_id="127.0.0.1:5555"):
    self.device_id = device_id
    self.auto_connect_adb()

  def auto_connect_adb(self):
    """Automatically starts the ADB server and connects to the target emulator device."""
    print(f"[ADB] Connecting to device {self.device_id}...")

    # 1. Start ADB Server if it's not running
    subprocess.run(adb_cmd("start-server"), capture_output=True)

    # 2. Check connected devices
    output = subprocess.check_output(adb_cmd("devices")).decode("utf-8")

    # 3. If device is not listed or offline, force connect
    if self.device_id not in output or "device" not in output:
      connect_res = subprocess.check_output(
          adb_cmd("connect", self.device_id)
      ).decode("utf-8")
      print(f"[ADB] {connect_res.strip()}")
      time.sleep(1)  # Give ADB a second to initialize the session
    else:
      print(f"[ADB] Already connected to {self.device_id}!")

  def get_screenshot(self):
    """Captures the current screen directly into memory as an OpenCV BGR image."""
    pipe = subprocess.Popen(
        adb_cmd("-s", self.device_id, "exec-out", "screencap", "-p"),
        stdout=subprocess.PIPE,
    )
    image_bytes = pipe.stdout.read()
    if not image_bytes:
      return None
    return cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)

  def find_image(self, screen, template_path, threshold=0.8):
    """Locates a template image on screen.

    Returns (found_boolean, q1_tuple, q3_tuple).
    """
    template = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if template is None:
      print(f"[Error] Template file not found: {template_path}")
      return False, (0, 0), (0, 0)

    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)

    if max_val >= threshold:
      h, w, _ = template.shape
      q1 = max_loc  # (x1, y1) Top-Left
      q3 = (max_loc[0] + w, max_loc[1] + h)  # (x2, y2) Bottom-Right
      return True, q1, q3

    return False, (0, 0), (0, 0)

  # ==========================================
  # 2. HUMAN TIMING & JITTER FUNCTIONS
  # ==========================================

  def human_delay(self, min_ms=120, max_ms=280):
    """Suspends execution for a randomized Gaussian duration simulating human reaction speed."""
    mean = (min_ms + max_ms) / 2.0
    std_dev = (max_ms - min_ms) / 6.0

    delay_ms = random.gauss(mean, std_dev)
    delay_ms = max(min_ms, min(delay_ms, max_ms))

    time.sleep(delay_ms / 1000.0)

  def shift_loop_rate(self, base_fps=30, jitter_pct=0.25):
    """Injects micro-jitter into the main loop iteration interval to prevent fixed-rate detection."""
    base_interval = 1.0 / base_fps
    jitter = random.uniform(-jitter_pct, jitter_pct) * base_interval
    time.sleep(max(0.005, base_interval + jitter))

  # ==========================================
  # 3. BOUNDING BOX TOUCH INPUTS
  # ==========================================

  def tap_box(self, q1, q3, add_reaction_time=True, min_ms=100, max_ms=220):
    """Taps a Gaussian-centered random coordinate inside a bounding box (q1=top-left, q3=bottom-right)."""
    if add_reaction_time:
      self.human_delay(min_ms, max_ms)

    x1, y1 = q1
    x2, y2 = q3

    center_x, center_y = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    std_x, std_y = (x2 - x1) / 6.0, (y2 - y1) / 6.0

    rand_x = int(max(x1, min(random.gauss(center_x, std_x), x2)))
    rand_y = int(max(y1, min(random.gauss(center_y, std_y), y2)))

    subprocess.run(
        adb_cmd("-s", self.device_id, "shell", "input", "tap", rand_x, rand_y)
    )

  def hold_box(self, q1, q3, hold_ms=500):
    """Simulates pressing down and holding inside the box area with randomized hold duration."""
    x1, y1 = q1
    x2, y2 = q3
    rand_x = random.randint(x1, x2)
    rand_y = random.randint(y1, y2)

    actual_hold = int(hold_ms * random.uniform(0.85, 1.15))

    subprocess.run(
        adb_cmd(
            "-s",
            self.device_id,
            "shell",
            "input",
            "swipe",
            rand_x,
            rand_y,
            rand_x,
            rand_y,
            actual_hold,
        )
    )

  # ==========================================
  # 4. SCENARIO UTILITIES
  # ==========================================

  def wait_and_click(
      self,
      template_path,
      timeout=15,
      threshold=0.8,
      add_reaction_time=True,
      min_ms=100,
      max_ms=220,
  ):
    """Waits for a template to appear on screen and clicks inside its bounding box."""
    start_time = time.time()
    while time.time() - start_time < timeout:
      screen = self.get_screenshot()
      if screen is not None:
        found, q1, q3 = self.find_image(screen, template_path, threshold)
        if found:
          self.tap_box(
              q1,
              q3,
              add_reaction_time=add_reaction_time,
              min_ms=min_ms,
              max_ms=max_ms,
          )
          return True
      self.shift_loop_rate(base_fps=10, jitter_pct=0.2)

    print(f"[Timeout] Could not find template '{template_path}' within {timeout}s.")
    return False
