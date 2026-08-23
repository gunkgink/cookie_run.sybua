import os
import sys

# Allow importing modules from the root directory (bot.py, constant.py)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import constant
from bots.bot_with_stat import CookieRunBotWithStat


def farm_box(bot: CookieRunBotWithStat):
  """AFK Routine Scenario based on your flowchart:

  Lobby Play -> Prep Play -> Run & Die -> Result OK -> [Mystery Box Branch] ->
  Return to Lobby
  """
  print("\n==============================================")
  print("   STARTING AFK MYSTERY BOX FARMING CYCLE   ")
  print("==============================================\n")
  bot.reset_loop_timer()

  # Step 1: Click the First "Play!" button (Lobby screen)
  print("1. Waiting for Lobby 'Play!' button...")
  if not bot.wait_and_click(constant.FIRST_SCREEN_PLAY_BUTTON, timeout=20,):
    print("[Error] Failed to find Lobby Play button.")
    return False
  bot.ensure_click(constant.FIRST_SCREEN_PLAY_BUTTON, max_attempts=4, interval_s=1.0,threshold=0.9)
  
  
  # Step 2: Click the Second "Play!" button (Upgrades/Boost screen)
  print("2. Waiting for Preparation 'Play!' button...")
  if not bot.wait_and_click(constant.SECOND_SCREEN_PLAY_BUTTON, timeout=15,):
    print("[Error] Failed to find Boost screen Play button.")
    return False
  bot.ensure_click(constant.SECOND_SCREEN_PLAY_BUTTON, max_attempts=4, interval_s=1.0)
  

  # Step 3: Game in progress (Run until dead) -> Wait for Result screen "OK" button
  print("3. Game started! Waiting for Cookie to run out of energy...")
  # Long timeout (e.g. 180s) to allow the cookie to run and die
  if not bot.wait_and_click(constant.END_SCREEN_OK, timeout=180,):
    print("[Error] Game result screen did not appear in time.")
    return False
  bot.ensure_click(constant.END_SCREEN_OK,max_attempts= 4, interval_s=1.0)
  print("4. Result screen cleared!")

  # Step 4: Check for Branching Path (Mystery Box vs Back to Lobby)
  # Check if 'open_all.png' appears within 5 seconds
  print("5. Checking for Mystery Box rewards...")
  has_boxes = bot.wait_and_click(constant.OPEN_ALL, timeout=5,)


  if has_boxes:
    print("   -> Mystery Box detected! Clicked 'Open All'.")
    # Step 5: Click 'Confirm' to dismiss the opened items
    if bot.wait_and_click(constant.CONFIRM, timeout=10,):
      print("   -> Rewards confirmed!")
    else:
      print("   -> [Warning] 'Confirm' button timed out.")
  else:
    print("   -> No Mystery Boxes dropped. Returning straight to Lobby.")

    print("\n==============================================")
    print("   AFK BOX FARM CYCLE COMPLETED SUCCESSFULLY!    ")
    print("==============================================\n")
  return True



def farm_coin(bot: CookieRunBotWithStat) -> bool:
  """Scenario implementation based on your updated flowchart:

  1. Start (Lobby Play) -> 2. Select Boost -> 3. Multi-Buy -> 4. Preparation Play
  -> 5. Relay Cookie Check -> 6. Result OK -> 7. Open All -> 8. Confirm ->
  Lobby.
  """
  print("\n==============================================")
  print("   STARTING AFK COIN FARMING CYCLE   ")
  print("==============================================\n")
  bot.reset_loop_timer()

  # --- STEP 1: Lobby -> Click "Play!" ---
  print("[Step 1] Waiting for Lobby 'Play!' button...")
  if not bot.wait_and_click(constant.FIRST_SCREEN_PLAY_BUTTON,timeout=20,threshold=0.9):
    print("❌ [Error] Could not find initial Lobby Play button.")
    return False
  bot.ensure_click(constant.FIRST_SCREEN_PLAY_BUTTON,max_attempts=4,interval_s=1,threshold=0.9)


  # --- STEP 2: Boost Screen -> Click Random Boost Chest ---
  print("[Step 2] Selecting Boost chest...")
  if not bot.wait_and_click(constant.SELECT_BOOST_BUTTON, timeout=8,):
    print("⚠️ [Warning] Could not find Boost Chest. Continuing anyway...")
    
    
  # --- STEP 3: Auto-Buy Boost ---
  print("[Step 3] Clicking Auto Buy button...")
  if not bot.wait_and_click(constant.AUTO_SELECT_BOOST_BUTTON,timeout=30,):
    print("⚠️ [Warning] Could not find auto random Boost. Continuing anyway...")
    
  if not bot.wait_and_click(constant.MULTI_BUY_BUTTON,timeout=5,):
    print("⚠️ [Warning] Could not find multi buy random Boost. Continuing anyway...")

  if bot.wait_until_disappears(constant.STOP_BUTTON,timeout = 90,):
    print("Process completed! Moving to the next step...")
  else:
    print("Game seems stuck or frozen.")


  # --- STEP 4: Upgrades/Boost Screen -> Click "Play!" ---
  print("[Step 4] Waiting for Preparation 'Play!' button...")
  if not bot.wait_and_click(constant.SECOND_SCREEN_PLAY_BUTTON,timeout=15,):
    print("❌ [Error] Could not find Boost Screen Play button.")
    return False
  bot.ensure_click(constant.SECOND_SCREEN_PLAY_BUTTON, max_attempts=4, interval_s=1.0)



  print(
      "Game in progress! Waiting for Cookie to run out of energy..."
  )
  
  
  # --- STEP 5: Check for Relay Cookie Activation Popup (If present) ---
  print("[Step 5] Checking for Relay Cookie activation popup...")
  has_relay = bot.wait_and_click(constant.ACTIVATE_RELAY_COOKIE_BUTTON, timeout=240, )
  if has_relay:
    print("   -> Relay Cookie activated.")

  # --- STEP 6: Run Phase -> Wait for End Screen "OK" Button ---
  if not bot.wait_and_click(constant.END_SCREEN_OK, timeout=60,):
    print("❌ [Error] Game result screen did not appear in time.")
    return False
  bot.ensure_click(constant.END_SCREEN_OK,max_attempts=4,interval_s=1)
  print("✔️ Result screen cleared!")


  # --- STEP 7: Mystery Box Branching (Open All) ---
  print("[Step 7] Checking for Mystery Box rewards...")
  has_boxes = bot.wait_and_click(constant.OPEN_ALL,timeout=6, )


  if has_boxes:
    print("   -> Mystery Box detected! Clicked 'Open All'.")
    # --- STEP 8: Confirm Opened Rewards ---
    print("[Step 8] Confirming Mystery Box items...")
    if bot.wait_and_click(constant.CONFIRM,timeout=8,):
      print("   -> Rewards confirmed successfully!")
    else:
      print("⚠️ [Warning] 'Confirm' button timed out.")
  else:
    print("   -> No Mystery Boxes dropped in this run.")

  print("\n==============================================")
  print("   AFK COIN FARM CYCLE COMPLETED SUCCESSFULLY!    ")
  print("==============================================\n")
  return True


def farm_box_fastStart_boost(bot: CookieRunBotWithStat) -> bool:
  """Scenario implementation based on your updated flowchart:

  1. Start (Lobby Play) -> 2. Select Boost -> 3. Multi-Buy -> 4. Preparation Play
  -> 5. Relay Cookie Check -> 6. Result OK -> 7. Open All -> 8. Confirm ->
  Lobby.
  """
  print("\n==============================================")
  print("   STARTING AFK COIN FARMING CYCLE   ")
  print("==============================================\n")
  bot.reset_loop_timer()

  # --- STEP 1: Lobby -> Click "Play!" ---
  print("[Step 1] Waiting for Lobby 'Play!' button...")
  if not bot.wait_and_click(constant.FIRST_SCREEN_PLAY_BUTTON,timeout=20,threshold=0.9):
    print("❌ [Error] Could not find initial Lobby Play button.")
    return False
  bot.ensure_click(constant.FIRST_SCREEN_PLAY_BUTTON,max_attempts=4,interval_s=1,threshold=0.9)


  # --- STEP 2: Boost Screen -> Click Random Boost Chest ---
  print("[Step 2] Selecting Boost chest...")
  if not bot.wait_and_click(constant.SELECT_BOOST_BUTTON, timeout=8,):
    print("⚠️ [Warning] Could not find Boost Chest. Continuing anyway...")
    
    
  # --- STEP 3: Auto-Buy Boost ---
  print("[Step 3] Clicking Auto Buy button...")
  if not bot.wait_and_click(constant.AUTO_SELECT_BOOST_BUTTON,timeout=30,):
    print("⚠️ [Warning] Could not find auto random Boost. Continuing anyway...")
    
  if not bot.wait_and_click(constant.MULTI_BUY_BUTTON,timeout=5,):
    print("⚠️ [Warning] Could not find multi buy random Boost. Continuing anyway...")

  if bot.wait_until_disappears(constant.STOP_BUTTON,timeout = 90,):
    print("Process completed! Moving to the next step...")
  else:
    print("Game seems stuck or frozen.")


  # --- STEP 4: Upgrades/Boost Screen -> Click "Play!" ---
  print("[Step 4] Waiting for Preparation 'Play!' button...")
  if not bot.wait_and_click(constant.SECOND_SCREEN_PLAY_BUTTON,timeout=15,):
    print("❌ [Error] Could not find Boost Screen Play button.")
    return False
  bot.ensure_click(constant.SECOND_SCREEN_PLAY_BUTTON, max_attempts=4, interval_s=1.0)



  print(
      "Game in progress! Waiting for Cookie to run out of energy..."
  )
  print("[Step 5] Checking for fast start activation popup...")
  has_fast_start = bot.wait_and_click(constant.FAST_START_BUTTON, timeout=13, add_reaction_time=False, min_ms=10, max_ms=10)
  if has_fast_start:
    print("   -> fast start activated.")
  
  
  # --- STEP 5: Check for Relay Cookie Activation Popup (If present) ---
  print("[Step 5] Checking for Relay Cookie activation popup...")
  has_relay = bot.wait_and_click(constant.ACTIVATE_RELAY_COOKIE_BUTTON, timeout=240,)
  if has_relay:
    print("   -> Relay Cookie activated.")

  # --- STEP 6: Run Phase -> Wait for End Screen "OK" Button ---
  if not bot.wait_and_click(constant.END_SCREEN_OK, timeout=60,):
    print("❌ [Error] Game result screen did not appear in time.")
    return False
  bot.ensure_click(constant.END_SCREEN_OK,max_attempts=4,interval_s=1)
  print("✔️ Result screen cleared!")


  # --- STEP 7: Mystery Box Branching (Open All) ---
  print("[Step 7] Checking for Mystery Box rewards...")
  has_boxes = bot.wait_and_click(constant.OPEN_ALL,timeout=6, )


  if has_boxes:
    print("   -> Mystery Box detected! Clicked 'Open All'.")
    # --- STEP 8: Confirm Opened Rewards ---
    print("[Step 8] Confirming Mystery Box items...")
    if bot.wait_and_click(constant.CONFIRM,timeout=8,):
      print("   -> Rewards confirmed successfully!")
    else:
      print("⚠️ [Warning] 'Confirm' button timed out.")
  else:
    print("   -> No Mystery Boxes dropped in this run.")

  print("\n==============================================")
  print("   AFK COIN FARM CYCLE COMPLETED SUCCESSFULLY!    ")
  print("==============================================\n")
  return True


def farm_box_boost(bot: CookieRunBotWithStat) -> bool:
  """Scenario implementation based on your updated flowchart:

  1. Start (Lobby Play) -> 2. Select Boost -> 3. Multi-Buy -> 4. Preparation Play
  -> 5. Relay Cookie Check -> 6. Result OK -> 7. Open All -> 8. Confirm ->
  Lobby.
  """
  print("\n==============================================")
  print("   STARTING AFK COIN FARMING CYCLE   ")
  print("==============================================\n")
  bot.reset_loop_timer()

  # --- STEP 1: Lobby -> Click "Play!" ---
  print("[Step 1] Waiting for Lobby 'Play!' button...")
  if not bot.wait_and_click(constant.FIRST_SCREEN_PLAY_BUTTON,timeout=20,threshold=0.9):
    print("❌ [Error] Could not find initial Lobby Play button.")
    return False
  bot.ensure_click(constant.FIRST_SCREEN_PLAY_BUTTON,max_attempts=4,interval_s=1,threshold=0.9)


  # --- STEP 2: Boost Screen -> Click Random Boost Chest ---
  print("[Step 2] Selecting Boost chest...")
  if not bot.wait_and_click(constant.SELECT_BOOST_BUTTON, timeout=8,):
    print("⚠️ [Warning] Could not find Boost Chest. Continuing anyway...")
    
    
  # --- STEP 3: Auto-Buy Boost ---
  print("[Step 3] Clicking Auto Buy button...")
  if not bot.wait_and_click(constant.AUTO_SELECT_BOOST_BUTTON,timeout=30,):
    print("⚠️ [Warning] Could not find auto random Boost. Continuing anyway...")
    
  if not bot.wait_and_click(constant.MULTI_BUY_BUTTON,timeout=5,):
    print("⚠️ [Warning] Could not find multi buy random Boost. Continuing anyway...")

  if bot.wait_until_disappears(constant.STOP_BUTTON,timeout = 90,):
    print("Process completed! Moving to the next step...")
  else:
    print("Game seems stuck or frozen.")


  # --- STEP 4: Upgrades/Boost Screen -> Click "Play!" ---
  print("[Step 4] Waiting for Preparation 'Play!' button...")
  if not bot.wait_and_click(constant.SECOND_SCREEN_PLAY_BUTTON,timeout=15,):
    print("❌ [Error] Could not find Boost Screen Play button.")
    return False
  bot.ensure_click(constant.SECOND_SCREEN_PLAY_BUTTON, max_attempts=4, interval_s=1.0)



  print(
      "Game in progress! Waiting for Cookie to run out of energy..."
  )
  
  
  # --- STEP 5: Check for Relay Cookie Activation Popup (If present) ---
  # print("[Step 5] Checking for Relay Cookie activation popup...")
  # has_relay = bot.wait_and_click(constant.ACTIVATE_RELAY_COOKIE_BUTTON, timeout=240, )
  # if has_relay:
  #   print("   -> Relay Cookie activated.")

  # --- STEP 6: Run Phase -> Wait for End Screen "OK" Button ---
  if not bot.wait_and_click(constant.END_SCREEN_OK, timeout=250,):
    print("❌ [Error] Game result screen did not appear in time.")
    return False
  bot.ensure_click(constant.END_SCREEN_OK,max_attempts=4,interval_s=1)
  print("✔️ Result screen cleared!")


  # --- STEP 7: Mystery Box Branching (Open All) ---
  print("[Step 7] Checking for Mystery Box rewards...")
  has_boxes = bot.wait_and_click(constant.OPEN_ALL,timeout=6, )


  if has_boxes:
    print("   -> Mystery Box detected! Clicked 'Open All'.")
    # --- STEP 8: Confirm Opened Rewards ---
    print("[Step 8] Confirming Mystery Box items...")
    if bot.wait_and_click(constant.CONFIRM,timeout=8,):
      print("   -> Rewards confirmed successfully!")
    else:
      print("⚠️ [Warning] 'Confirm' button timed out.")
  else:
    print("   -> No Mystery Boxes dropped in this run.")

  print("\n==============================================")
  print("   AFK COIN FARM CYCLE COMPLETED SUCCESSFULLY!    ")
  print("==============================================\n")
  return True