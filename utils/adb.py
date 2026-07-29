import os
import shutil


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOCAL_ADB = os.path.join(PROJECT_ROOT, "adb.exe")


def adb_path():
  """Returns the bundled adb.exe when present, otherwise falls back to PATH."""
  return LOCAL_ADB if os.path.exists(LOCAL_ADB) else (shutil.which("adb") or "adb")


def adb_cmd(*args):
  return [adb_path(), *map(str, args)]
