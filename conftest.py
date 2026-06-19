"""
conftest.py – Seed minimum test data before running selenium_tests.py
=====================================================================
Runs once per test session (session-scoped fixture).
Checks what's missing and creates only what's needed:

  1. Category  (required by Book)
  2. Language  (required by Book)
  3. Book      (auto-creates 8 available ItemCopies — used by F004 View Library Items)

F003 (Profile Management) uses the admin account which already exists via DbInitializer.
"""

import pytest
import time
import os
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

BASE_URL    = "http://localhost:5270"
ADMIN_EMAIL = "adminuser@gmail.com"
ADMIN_PASS  = "Admin@123"

# Seed-data constants
SEED_CATEGORY  = "General"
SEED_LANGUAGE  = "English"
SEED_BOOK_TITLE = "Test Book - Selenium Seed"   # ASCII hyphen
SEED_BOOK_ISBN  = "ISBN 9780000000001"          # valid: matches [RegularExpression]


# ─── Driver helper ──────────────────────────────────────────────────────────
def _get_driver():
    opts = Options()
    opts.add_argument("--window-size=1280,900")
    opts.add_argument("--disable-notifications")
    drv = webdriver.Chrome(options=opts)
    drv.implicitly_wait(8)
    return drv


def _admin_login(driver):
    driver.get(BASE_URL + "/Identity/Account/Login")
    driver.find_element(By.ID, "Input_Username").send_keys(ADMIN_EMAIL)
    driver.find_element(By.ID, "Input_Password").send_keys(ADMIN_PASS)
    driver.find_element(By.ID, "login-submit").click()
    time.sleep(1.5)
    return "Login" not in driver.title


def _page_text(driver):
    return driver.page_source.lower()


# ─── Seed steps ─────────────────────────────────────────────────────────────

def _ensure_category(driver):
    """Ensure at least one Book-type category exists."""
    driver.get(BASE_URL + "/Admin/Category")
    time.sleep(1)

    book_cat_present = False
    try:
        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 2 and "book" in cells[1].text.lower():
                book_cat_present = True
                break
    except Exception:
        pass

    if book_cat_present:
        print(f"  [seed] Book-type category already exists – skipping.")
        return

    print(f"  [seed] Creating category '{SEED_CATEGORY}' (ItemType=Book) via inline form…")
    try:
        f = driver.find_element(By.ID, "Name")
        f.clear()
        f.send_keys(SEED_CATEGORY)
    except Exception as ex:
        print(f"  [seed] Warning: Name field not found: {ex}")

    try:
        it_sel = Select(driver.find_element(By.NAME, "ItemType"))
        for opt in it_sel.options:
            if "book" in opt.text.lower():
                it_sel.select_by_value(opt.get_attribute("value"))
                break
    except Exception as ex:
        print(f"  [seed] Warning: ItemType select not found: {ex}")

    try:
        driver.find_element(
            By.CSS_SELECTOR, "form[action*='CreateorUpdate'] button[type='submit']"
        ).click()
    except Exception as ex:
        print(f"  [seed] Warning: submit button not found: {ex}")
    time.sleep(1.2)
    print(f"  [seed] Category created.")


def _ensure_language(driver):
    """Ensure at least one language exists."""
    driver.get(BASE_URL + "/Admin/Language")
    time.sleep(1)

    try:
        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        if rows:
            print(f"  [seed] Language already exists – skipping.")
            return
    except Exception:
        pass

    print(f"  [seed] Creating language '{SEED_LANGUAGE}' via inline form…")
    try:
        f = driver.find_element(By.ID, "Name")
        f.clear()
        f.send_keys(SEED_LANGUAGE)
    except Exception as ex:
        print(f"  [seed] Warning: Name field not found: {ex}")

    try:
        driver.find_element(
            By.CSS_SELECTOR, "form[action*='CreateorUpdate'] button[type='submit']"
        ).click()
    except Exception as ex:
        print(f"  [seed] Warning: submit button not found: {ex}")
    time.sleep(1.2)
    print(f"  [seed] Language created.")


def _ensure_book(driver):
    """
    Ensure the seed book exists with exactly 8 copies.

    Deletes and recreates the book each session so tests always start with
    8 fresh available copies regardless of any leftover borrow records.
    """
    import re as _re

    driver.get(BASE_URL + "/Admin/Book")
    time.sleep(1)

    if SEED_BOOK_ISBN in driver.page_source:
        print(f"  [seed] Book '{SEED_BOOK_TITLE}' already exists – deleting to reset copies…")
        try:
            edit_link = driver.find_element(
                By.XPATH,
                f"//tr[contains(.,'{SEED_BOOK_ISBN}')]"
                f"//a[contains(@href,'/Admin/Book/Edit/') or contains(@href,'/Book/Edit/')]"
            )
            href = edit_link.get_attribute("href")
            m = _re.search(r'/Edit/(\d+)', href)
            if m:
                book_id = m.group(1)
                driver.get(BASE_URL + f"/Admin/Book/Delete/{book_id}")
                time.sleep(1.5)
                print(f"  [seed] Seed book (ID={book_id}) deleted.")
            else:
                print(f"  [seed] Could not parse book ID — skipping delete.")
        except Exception as ex:
            print(f"  [seed] Delete step failed: {ex} — continuing to create.")

    print(f"  [seed] Creating book '{SEED_BOOK_TITLE}'…")
    try:
        driver.find_element(
            By.XPATH,
            "//a[contains(text(),'Add') or contains(text(),'Create') or contains(text(),'New')]"
        ).click()
    except Exception:
        driver.get(BASE_URL + "/Admin/Book/Create")
    time.sleep(1)

    for sel in [(By.ID, "Title"), (By.NAME, "Title")]:
        try:
            f = driver.find_element(*sel); f.clear(); f.send_keys(SEED_BOOK_TITLE); break
        except Exception:
            continue

    for sel in [(By.ID, "ISBN"), (By.NAME, "ISBN")]:
        try:
            f = driver.find_element(*sel); f.clear(); f.send_keys(SEED_BOOK_ISBN); break
        except Exception:
            continue

    try:
        sel_el = Select(driver.find_element(By.ID, "Edition"))
        sel_el.select_by_index(1)
    except Exception:
        pass

    try:
        cat_el = Select(driver.find_element(By.ID, "CategoryId"))
        for opt in cat_el.options:
            if opt.get_attribute("value"):
                cat_el.select_by_value(opt.get_attribute("value")); break
    except Exception:
        pass

    try:
        lang_el = Select(driver.find_element(By.ID, "LanguageId"))
        for opt in lang_el.options:
            if opt.get_attribute("value"):
                lang_el.select_by_value(opt.get_attribute("value")); break
    except Exception:
        pass

    for sel in [(By.ID, "NumberOfCopies"), (By.NAME, "NumberOfCopies")]:
        try:
            f = driver.find_element(*sel); f.clear(); f.send_keys("8"); break
        except Exception:
            continue

    for sel in [(By.ID, "Description"), (By.NAME, "Description"), (By.TAG_NAME, "textarea")]:
        try:
            f = driver.find_element(*sel); f.clear(); f.send_keys("Selenium seed book for automated testing."); break
        except Exception:
            continue

    try:
        driver.find_element(
            By.CSS_SELECTOR, "input[type='submit'][value='Create']"
        ).click()
    except Exception as ex:
        print(f"  [seed] Warning: Create button click failed: {ex}")
    time.sleep(1.5)

    driver.get(BASE_URL + "/Admin/Book")
    time.sleep(1)
    if SEED_BOOK_ISBN in driver.page_source:
        print(f"  [seed] Book created and verified (ISBN {SEED_BOOK_ISBN} found on Index).")
    else:
        print(f"  [seed] WARNING: Book creation may have failed — ISBN not found on Index.")


# ─── Session-scoped fixture ──────────────────────────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def seed_test_data():
    """
    Runs ONCE before the entire test session.
    Seeds minimum data needed by F004 (library items / book copies).
    F003 (Profile Management) uses the admin account created by DbInitializer.
    """
    print("\n\n══════════════════════════════════════════")
    print("  Seeding test data (runs once per session)")
    print("══════════════════════════════════════════")

    driver = _get_driver()
    try:
        ok = _admin_login(driver)
        if not ok:
            pytest.exit("Seed FAILED: Could not log in as admin. "
                        "Is the LMS running at http://localhost:5270?")

        _ensure_category(driver)
        _ensure_language(driver)
        _ensure_book(driver)

        print("══════════════════════════════════════════")
        print("  Seed complete — starting tests")
        print("══════════════════════════════════════════\n")
    finally:
        driver.quit()

    yield   # tests run here
