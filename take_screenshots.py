"""
Screenshot capture script for Report 4 evidence.
Run this script on the Windows machine where LMS is running.
It will save 8 screenshots to the screenshots/ folder.

Requirements: pip install selenium
Make sure ChromeDriver is in PATH and matches your Chrome version.
"""

import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:5270"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def get_driver():
    options = Options()
    options.add_argument("--window-size=1440,900")
    options.add_argument("--force-device-scale-factor=1")
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    return driver

def shot(driver, name):
    path = os.path.join(SCREENSHOT_DIR, f"{name}.png")
    driver.save_screenshot(path)
    print(f"  Saved: {name}.png")

print("=== Taking screenshots for Report 4 ===\n")

# ── Screenshot 1: Login page (blank) ─────────────────────────────────────────
print("[1/8] Login page...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Login")
time.sleep(1)
shot(d, "sc_01_login_page")
d.quit()

# ── Screenshot 2: Login form filled ─────────────────────────────────────────
print("[2/8] Login form filled...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Login")
time.sleep(1)
d.find_element(By.ID, "Input_Username").send_keys("adminuser@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Admin@123")
shot(d, "sc_02_login_credentials")
d.quit()

# ── Screenshot 3: Login success ──────────────────────────────────────────────
print("[3/8] Login success...")
d = get_driver()
w = WebDriverWait(d, 10)
d.get(BASE_URL + "/Identity/Account/Login")
time.sleep(1)
d.find_element(By.ID, "Input_Username").send_keys("adminuser@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Admin@123")
d.find_element(By.ID, "login-submit").click()
time.sleep(2)
shot(d, "sc_03_login_success")
# Logout
try:
    d.find_element(By.ID, "logoutForm").submit()
    time.sleep(1)
except:
    pass
d.quit()

# ── Screenshot 4: Invalid login error ────────────────────────────────────────
print("[4/8] Invalid login error...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Login")
time.sleep(1)
d.find_element(By.ID, "Input_Username").send_keys("wronguser@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Admin@123")
d.find_element(By.ID, "login-submit").click()
time.sleep(1.5)
shot(d, "sc_04_login_error")
d.quit()

# ── Screenshot 5: Registration page (blank) ──────────────────────────────────
print("[5/8] Registration page...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Register")
time.sleep(1)
shot(d, "sc_05_register_page")
d.quit()

# ── Screenshot 6: Registration form filled ───────────────────────────────────
print("[6/8] Registration form filled...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Register")
time.sleep(1)
d.find_element(By.ID, "Input_FullName").send_keys("Test Member")
d.find_element(By.ID, "Input_Email").send_keys("testmember_demo@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Test@123456")
d.find_element(By.ID, "Input_ConfirmPassword").send_keys("Test@123456")
shot(d, "sc_06_register_filled")
d.quit()

# ── Screenshot 7: Registration success ───────────────────────────────────────
print("[7/8] Registration success modal...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Register")
time.sleep(1)
ts = str(int(time.time()))
d.find_element(By.ID, "Input_FullName").send_keys("Test Member")
d.find_element(By.ID, "Input_Email").send_keys(f"testmember{ts}@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Test@123456")
d.find_element(By.ID, "Input_ConfirmPassword").send_keys("Test@123456")
d.find_element(By.ID, "registerSubmit").click()
time.sleep(2)
shot(d, "sc_07_register_success")
d.quit()

# ── Screenshot 8: Password mismatch ─────────────────────────────────────────
print("[8/8] Password mismatch error...")
d = get_driver()
d.get(BASE_URL + "/Identity/Account/Register")
time.sleep(1)
d.find_element(By.ID, "Input_FullName").send_keys("Test User")
d.find_element(By.ID, "Input_Email").send_keys("mismatch@gmail.com")
d.find_element(By.ID, "Input_Password").send_keys("Test@123456")
d.find_element(By.ID, "Input_ConfirmPassword").send_keys("Different@999")
d.find_element(By.ID, "registerSubmit").click()
time.sleep(1.5)
shot(d, "sc_08_register_mismatch")
d.quit()

print(f"\n=== Done! 8 screenshots saved to: {SCREENSHOT_DIR} ===")
print("Now go back to Claude to rebuild the document.")
