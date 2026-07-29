# Now you can import from the bots package cleanly:
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import cv2
from bots.bot import CookieRunBot
bot = CookieRunBot(device_id="127.0.0.1:5555")
screen = bot.get_screenshot()

if screen is not None:
  cv2.imwrite("raw_lobby.png", screen)
  print(" Saved 'raw_lobby.png'! Open this file to crop your buttons.")
else:
  print(" Could not capture screen.")