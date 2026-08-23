import os
import random
import sys
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATS_DIR = os.path.join(PROJECT_ROOT, "stats")
sys.path.append(PROJECT_ROOT)

from bots.bot_with_stat import CookieRunBotWithStat
from constant import DEVICE_ID
from scenarios.afk_scenarios import farm_coin, farm_box, farm_box_boost, farm_box_fastStart_boost


SCENARIOS = {
    # "1": ("farm_box", farm_mystery_box),
    "1": ("farm_coin", farm_coin),
    "2": ("farm_box_2",farm_box_fastStart_boost),
    "3": ("farm_box_3", farm_box),
    "4": ("farm_box_6",farm_box_boost),
    "5": ("farm_box_7",farm_box_boost)
}


def save_current_log(bot, scenario_name):
  os.makedirs(STATS_DIR, exist_ok=True)
  if bot.log_df.empty:
    print("\nNo log records to save.")
    return

  bot.save_log_to_csv(
      stats_path_for(scenario_name),
      scenario_name=scenario_name,
  )
  print("\nsave log complete!")


def stats_path_for(scenario_name):
  return os.path.join(STATS_DIR, f"{scenario_name}.csv")


if __name__ == "__main__":
  bot = CookieRunBotWithStat(device_id=DEVICE_ID)

  print("====================================")
  print("   COOKIE RUN SCENARIO AUTOMATOR    ")
  print("====================================")
  print("1. AFK Coin Farm")
  print("2. AFK Box2 Farm")
  print("3. AFK Box3 Farm")
  print("4. AFK Box6 Farm")
  print("5. AFK Box7 Farm")
  print("====================================")

  choice = input("Select scenario").strip()
  runs = int(input("How many loops?: "))

  if choice not in SCENARIOS:
    print("Invalid scenario choice.")
    sys.exit(1)

  scenario_name, scenario_func = SCENARIOS[choice]

  print(f"\nStarting {scenario_name} for {runs} loop(s)...\n")

  try:
    for i in range(1, runs + 1):
      print(f"=== Loop [{i} / {runs}] ===")
      success = scenario_func(bot)

      if not success:
        print(f"Loop {i} failed or target button was not found. Stopping bot.")
        break

      time.sleep(random.uniform(3.5, 11))

    print("\nAll loops finished.")
  except KeyboardInterrupt:
    print("\nStopped early. Saving current log...")
  except Exception as error:
    print(f"\nError before all loops completed: {error}")
    print("Saving current log before exit...")
    raise
  finally:
    save_current_log(bot, scenario_name)
    # bot.force_kill_ldplayer()
  
