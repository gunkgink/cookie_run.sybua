import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import cv2
from bots.bot import CookieRunBot
import constant

bot = CookieRunBot(constant.DEVICE_ID)
# ดึงภาพหน้าจอปัจจุบัน
screen = bot.get_screenshot()

# โหลดแม่แบบ
template = cv2.imread(constant.FIRST_SCREEN_PLAY_BUTTON)

# สแกนหาความคุ้นเคย
res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

print(f"ค่า Match Score ที่ได้ดีที่สุดคือ: {max_val:.4f}")