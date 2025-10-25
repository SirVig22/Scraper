import os
import threading
import subprocess
import time
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_scraper():
    print("Starting scraper.py...")
    subprocess.call(["python", os.path.join(BASE_DIR, "scraper.py")])  # Runs once and exits

def run_bot():
    print("Starting bot.py...")
    subprocess.call(["python", os.path.join(BASE_DIR, "bot.py")])  # Runs continuously

bot_thread = threading.Thread(target=run_bot)
bot_thread.start()

time.sleep(6)

while True:
    cooldown = random.randint(10, 100)
    print(f"Cooldown: {cooldown}s")
    run_scraper()
    time.sleep(cooldown) 