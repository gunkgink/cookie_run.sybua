from datetime import datetime
import os
import random
import subprocess
import time
import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import constant
from utils.adb import adb_cmd
from utils import mapper

class CookieRunBotWithStat:

  def __init__(self, device_id="127.0.0.1:5555"):
    self.device_id = device_id
    self.screen_width = 1600
    self.screen_height = 900
    self.auto_connect_adb()

    # --- Data logging columns ---
    self.log_columns = [
        "loop_id",
        "relative_time_str",
        "elapsed_seconds",
        "action_type",
        "target_name",
        "tap_x",
        "tap_y",
        "reaction_delay_ms",
        "action_duration_ms",
    ]
    self.log_df = pd.DataFrame(columns=self.log_columns)

    self.current_loop_id = 0
    self.loop_start_time = time.time()

  def reset_loop_timer(self, loop_id=None):
    """Resets the timer so every new loop starts fresh at 0m 0s 000ms."""
    if loop_id is not None:
      self.current_loop_id = loop_id
    else:
      self.current_loop_id += 1

    self.loop_start_time = time.time()
    # Log loop initialization
    # self._add_log_entry(
    #     action_type="LOOP_START", target_name=f"Loop {self.current_loop_id}"
    # )
    print(
        f"\n[Timer Reset] Started Loop #{self.current_loop_id} at 0 min 0 sec"
        " 000 ms"
    )

  def format_relative_time(self, elapsed):
    """Formats raw seconds into 'X min Y sec Z ms' string (e.g.

    0 min 1 sec 010 ms).
    """
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)
    milliseconds = int((elapsed - int(elapsed)) * 1000)
    return f"{minutes} min {seconds} sec {milliseconds:03d} ms"

  def auto_connect_adb(self):
    """Starts ADB server and connects to target device."""
    print(f"[ADB] Connecting to device {self.device_id}...")
    subprocess.run(adb_cmd("start-server"), capture_output=True)

    output = subprocess.check_output(adb_cmd("devices")).decode("utf-8")
    if self.device_id not in output or "device" not in output:
      connect_res = subprocess.check_output(
          adb_cmd("connect", self.device_id)
      ).decode("utf-8")
      print(f"[ADB] {connect_res.strip()}")
      time.sleep(1)
    else:
      print(f"[ADB] Already connected to {self.device_id}!")

  # ==========================================
  # LOGGING HELPERS
  # ==========================================
  def _add_log_entry(
      self,
      action_type,
      target_name="",
      tap_x=np.nan,
      tap_y=np.nan,
      reaction_delay_ms=0.0,
      action_duration_ms=0.0,
  ):
    """Appends a single action record to the pandas DataFrame."""
    now = time.time()
    elapsed = now - self.loop_start_time
    rel_time_str = self.format_relative_time(elapsed)

    entry = {
        "loop_id": self.current_loop_id,
        "relative_time_str": rel_time_str,
        "elapsed_seconds": round(elapsed, 3),
        "action_type": action_type,
        "target_name": target_name,
        "tap_x": tap_x,
        "tap_y": tap_y,
        "reaction_delay_ms": round(reaction_delay_ms, 2),
        "action_duration_ms": round(action_duration_ms, 2),
    }

    self.log_df = pd.concat(
        [self.log_df, pd.DataFrame([entry])], ignore_index=True
    )
    if action_type in ["TAP", "HOLD"]:
      print(f"[{rel_time_str}] Action: {action_type} -> {target_name} at X:{tap_x}, Y:{tap_y}")


  def save_log_to_csv(self, filename="click_logs.csv", scenario_name=None):
    
    """Saves metrics to CSV, putting the newest run at the top."""
    save_path = filename
    new_log_df = self.log_df.copy()

    if scenario_name is not None:
      new_log_df.insert(0, "scenario", scenario_name)

    new_log_df.insert(0, "run_saved_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    if os.path.exists(save_path):
      old_log_df = pd.read_csv(save_path)

      for column in new_log_df.columns:
        if column not in old_log_df.columns:
          old_log_df[column] = np.nan
      for column in old_log_df.columns:
        if column not in new_log_df.columns:
          new_log_df[column] = np.nan

      new_log_df = new_log_df[old_log_df.columns]
      save_df = pd.concat([new_log_df, old_log_df], ignore_index=True)
    else:
      save_df = new_log_df

    save_df.to_csv(save_path, index=False)
    print(f"[Log] Successfully saved {len(new_log_df)} new records to '{save_path}'.")

  # ==========================================
  # SCREEN & OPENCV
  # ==========================================
  def get_screenshot(self):
    """Captures screen image via ADB exec-out."""
    pipe = subprocess.Popen(
        adb_cmd("-s", self.device_id, "exec-out", "screencap", "-p"),
        stdout=subprocess.PIPE,
    )
    image_bytes = pipe.stdout.read()
    if not image_bytes:
      return None
    return cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)

  def find_image(self, screen, template_path, threshold=0.8):
    """Locates template image on screen."""
    template = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if template is None:
      return False, (0, 0), (0, 0)

    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)

    if max_val >= threshold:
      h, w, _ = template.shape
      q1 = max_loc
      q3 = (max_loc[0] + w, max_loc[1] + h)
      return True, q1, q3

    return False, (0, 0), (0, 0)

  # ==========================================
  # TIMING & TOUCH INPUTS
  # ==========================================
  def human_delay(self, min_ms=120, max_ms=280):
    mean = (min_ms + max_ms) / 2.0
    std_dev = (max_ms - min_ms) / 6.0
    delay_ms = random.gauss(mean, std_dev)
    delay_ms = max(min_ms, min(delay_ms, max_ms))
    time.sleep(delay_ms / 1000.0)
    return delay_ms

  def shift_loop_rate(self, base_fps=30, jitter_pct=0.25):
    base_interval = 1.0 / base_fps
    jitter = random.uniform(-jitter_pct, jitter_pct) * base_interval
    time.sleep(max(0.005, base_interval + jitter))

  def truncated_gauss(self ,mean, std_dev, low, high):
      """Generates Gaussian random variables strictly bounded between `low` and `high`
  
      without edge-clipping spikes.
      """
      while True:
        val = random.gauss(mean, std_dev)
        if low <= val <= high:
          return val
        
  def tap_box(
      self,
      q1,
      q3,
      add_reaction_time=True,
      min_ms=100,
      max_ms=220,
      post_delay_ms=(500, 800),
      target_name="Unknown",
  ):
    t_start = time.time()
    delay_applied = 0.0

    if add_reaction_time:
      delay_applied = self.human_delay(min_ms, max_ms)

    x1, y1 = q1
    x2, y2 = q3

    center_x, center_y = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    std_x, std_y = (x2 - x1) / 6.0, (y2 - y1) / 6.0

    rand_x = int(max(x1, min(random.gauss(center_x, std_x), x2)))
    rand_y = int(max(y1, min(random.gauss(center_y, std_y), y2)))

    subprocess.run(
        adb_cmd("-s", self.device_id, "shell", "input", "tap", rand_x, rand_y)
    )

    if post_delay_ms:
      time.sleep(random.uniform(post_delay_ms[0], post_delay_ms[1]) / 1000.0)

    t_end = time.time()

    self._add_log_entry(
        action_type="TAP",
        target_name=os.path.basename(target_name),
        tap_x=rand_x,
        tap_y=rand_y,
        reaction_delay_ms=delay_applied,
        action_duration_ms=(t_end - t_start) * 1000,
    )
  


  def ensure_click(
        self,
        template_path,
        max_attempts=5,
        interval_s=1.2,
        threshold=0.8,
        add_reaction_time=True,
    ):
      """Repeatedly taps a template until it disappears from the screen,

      ensuring the game registered the click.
      """
      target_label = os.path.basename(template_path)

      for attempt in range(1, max_attempts + 1):
        screen = self.get_screenshot()
        if screen is None:
          continue

        found, q1, q3 = self.find_image(screen, template_path, threshold)
        button_key = mapper.TEMPLATE_PATH_TO_NAME[template_path]
        q1, q3 = mapper.BUTTON_BOXES[button_key]

        # If the button is gone, the click successfully registered and transitioned!
        if not found:
          print(f"[Ensure Click] '{target_label}' is gone! Transition successful.")
          return True

        print(
            f"[Ensure Click] Target '{target_label}' still visible. Tapping"
            f" (Attempt {attempt}/{max_attempts})..."
        )
        self.tap_box(
            q1,
            q3,
            add_reaction_time=add_reaction_time,
            target_name=target_label,
        )

        # Wait to allow game UI/animation to react before checking again
        time.sleep(interval_s)

      # Final check after attempts
      screen = self.get_screenshot()
      if screen is not None:
        found, _, _ = self.find_image(screen, template_path, threshold)
        return not found

      return False  

  def wait_and_click(
      self,
      template_path,
      timeout=15,
      threshold=0.8,
      add_reaction_time=True,
      min_ms=100,
      max_ms=220,
  ):
    start_time = time.time()
    target_label = os.path.basename(template_path)

    while time.time() - start_time < timeout:
      screen = self.get_screenshot()
      if screen is not None:
        found, q1, q3 = self.find_image(screen, template_path, threshold)
        if found:
          button_key = mapper.TEMPLATE_PATH_TO_NAME[template_path]
          q1, q3 = mapper.BUTTON_BOXES[button_key]
          self.tap_box(
              q1,
              q3,
              add_reaction_time=add_reaction_time,
              min_ms=min_ms,
              max_ms=max_ms,
              target_name=target_label,
          )
          return True
      self.shift_loop_rate(base_fps=10, jitter_pct=0.2)

    print(f"[Timeout] Could not find template '{target_label}' within {timeout}s.")
    return False
  
  def wait_until_disappears(
        self, template_path, timeout=60, threshold=0.8, check_interval_s=0.5
    ):
      """Blocks execution and waits until a specific template/button is NO LONGER visible on screen."""
      start_time = time.time()
      target_label = os.path.basename(template_path)

      print(f"[Wait] Waiting for '{target_label}' to disappear...")

      while time.time() - start_time < timeout:
        screen = self.get_screenshot()
        if screen is not None:
          found, _, _ = self.find_image(screen, template_path, threshold)

          # If the template is no longer found on screen, we break and continue!
          if not found:
            elapsed = round(time.time() - start_time, 2)
            print(f"✔️ '{target_label}' disappeared after {elapsed}s.")
            return True

        # Sleep briefly between screenshot checks
        time.sleep(check_interval_s)

      print(
        f"❌ [Timeout] '{target_label}' was still visible after {timeout}s."
      )
      return False

  def force_kill_ldplayer(self):
    """Force terminates all running LDPlayer processes on Windows."""
    print("[LDPlayer] Force-killing LDPlayer process...")
    try:
      # Kill the main LDPlayer UI process
      subprocess.run("taskkill /F /IM DNPlayer.exe", shell=True, check=False)
      # Kill the virtualbox headless engine process
      subprocess.run("taskkill /F /IM LdBoxHeadless.exe", shell=True, check=False)
      print("✔️ [LDPlayer] Successfully terminated LDPlayer processes.")
      return True
    except Exception as e:
      print(f"❌ [Error] Failed to kill LDPlayer process: {e}")
      return False
