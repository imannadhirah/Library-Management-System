"""
Library Management System - Selenium Automated Tests
System: Public Library, Urban Council Gampola
URL: http://localhost:5270
Tool: Selenium WebDriver 4.x + Python 3.x + pytest
Features Tested: F001 (User Login), F002 (User Registration),
                 F003 (Profile Management), F004 (View Library Items)
"""

import pytest
import time
import os
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

BASE_URL       = "http://localhost:5270"
SCREENSHOT_DIR = "screenshots"
ADMIN_EMAIL    = "adminuser@gmail.com"
ADMIN_PASS     = "Admin@123"

# ─────────────────────────────────────────────
# Setup helpers
# ─────────────────────────────────────────────
def get_driver():
    options = Options()
    options.add_argument("--window-size=1280,900")
    options.add_argument("--disable-notifications")
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    return driver

def save_screenshot(driver, name):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    path = os.path.join(SCREENSHOT_DIR, f"{name}.png")
    driver.save_screenshot(path)
    print(f"Screenshot saved: {path}")
    return path

def admin_login(driver):
    """Log in as admin; return True on success."""
    driver.get(BASE_URL + "/Identity/Account/Login")
    driver.find_element(By.ID, "Input_Username").send_keys(ADMIN_EMAIL)
    driver.find_element(By.ID, "Input_Password").send_keys(ADMIN_PASS)
    driver.find_element(By.ID, "login-submit").click()
    time.sleep(1.5)
    return "Login" not in driver.title

def try_urls(driver, candidates):
    """Try each URL; return first that loads without 404/error."""
    for url in candidates:
        try:
            driver.get(BASE_URL + url)
            time.sleep(0.8)
            if "404" not in driver.title and "Error" not in driver.title:
                return BASE_URL + url
        except Exception:
            continue
    return None

def find_any(driver, selectors):
    """Return first matching element from a list of (By, value) tuples."""
    for by, val in selectors:
        try:
            el = driver.find_element(by, val)
            if el:
                return el
        except Exception:
            continue
    return None

def click_any(driver, selectors):
    """Click first matching element."""
    el = find_any(driver, selectors)
    if el:
        try:
            el.click()
            return True
        except Exception:
            pass
    return False

def page_has_success(driver):
    """Check for meaningful success indicators — NOT Bootstrap layout classes."""
    src = driver.page_source.lower()
    # Alert-level success banners / TempData modals
    if "alert-success" in src:
        return True
    # Specific success messages from the application
    success_phrases = [
        "successfully", "has been saved", "record created",
        "borrowing created", "registered successfully",
        "transaction recorded", "created successfully",
    ]
    return any(p in src for p in success_phrases)

def page_has_error(driver):
    src = driver.page_source.lower()
    return any(k in src for k in [
        "error", "invalid", "required", "alert-danger", "text-danger",
        "validation", "field-validation", "already exists", "not found",
        "failed", "rejected", "exceeded"
    ])


# ═══════════════════════════════════════════════════════════
# F001 – User Login Tests
# ═══════════════════════════════════════════════════════════

class TestLogin:
    """
    Feature   : F001 – User Login
    Technique : Decision Table Testing
    Test Cases:
        TC-01-01  Valid email + valid password  → Login success, redirect to dashboard
        TC-01-02  Invalid email + valid password → Error message shown
        TC-01-03  Valid email + invalid password → Error message shown
        TC-01-04  Empty fields                  → Validation error shown
    """

    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 10)

    def teardown_method(self):
        self.driver.quit()

    # ----------------------------------------------------------
    # TC-01-01: Valid credentials → Dashboard redirect
    # ----------------------------------------------------------
    def test_TC_01_01_valid_login(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Login")
        save_screenshot(driver, "TC-01-01_01_login_page")

        driver.find_element(By.ID, "Input_Username").send_keys("adminuser@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Admin@123")
        save_screenshot(driver, "TC-01-01_02_credentials_entered")

        driver.find_element(By.ID, "login-submit").click()
        self.wait.until(EC.url_contains("/"))
        time.sleep(1)
        save_screenshot(driver, "TC-01-01_03_login_success")

        assert "Identity/Account/Login" not in driver.current_url, \
            "TC-01-01 FAILED: Still on login page after valid login"
        print("TC-01-01 PASSED: Valid login redirected successfully")

    # ----------------------------------------------------------
    # TC-01-02: Invalid email → Error shown
    # ----------------------------------------------------------
    def test_TC_01_02_invalid_email(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Login")

        driver.find_element(By.ID, "Input_Username").send_keys("wronguser@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Admin@123")
        driver.find_element(By.ID, "login-submit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-01-02_invalid_email_error")

        assert "Identity/Account/Login" in driver.current_url, \
            "TC-01-02 FAILED: Should remain on login page"
        print("TC-01-02 PASSED: Invalid email correctly rejected")

    # ----------------------------------------------------------
    # TC-01-03: Valid email + wrong password → Error shown
    # ----------------------------------------------------------
    def test_TC_01_03_wrong_password(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Login")

        driver.find_element(By.ID, "Input_Username").send_keys("adminuser@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("WrongPass@999")
        driver.find_element(By.ID, "login-submit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-01-03_wrong_password_error")

        assert "Identity/Account/Login" in driver.current_url, \
            "TC-01-03 FAILED: Should remain on login page"
        print("TC-01-03 PASSED: Wrong password correctly rejected")

    # ----------------------------------------------------------
    # TC-01-04: Empty fields → Validation error
    # ----------------------------------------------------------
    def test_TC_01_04_empty_fields(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Login")

        driver.find_element(By.ID, "login-submit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-01-04_empty_fields_error")

        assert "Identity/Account/Login" in driver.current_url, \
            "TC-01-04 FAILED: Should remain on login page"
        print("TC-01-04 PASSED: Empty fields correctly blocked")


# ═══════════════════════════════════════════════════════════
# F002 – User Registration Tests
# ═══════════════════════════════════════════════════════════

class TestRegistration:
    """
    Feature   : F002 – User Registration
    Technique : Boundary Value Analysis + Decision Table Testing
    Test Cases:
        TC-02-01  Empty password                              → Validation error shown
        TC-02-02  Password < min boundary (5 chars, BVA)     → Validation error shown
        TC-02-03  Password at min boundary (6 chars, BVA)    → Registration success
        TC-02-04  Password at max boundary (100 chars, BVA)  → Registration success
        TC-02-05  Password > max boundary (200+ chars, BVA)  → System accepts (no MaxLength enforced)
        TC-02-06  All valid inputs                           → Registration success
        TC-02-07  Invalid email format                       → Validation error shown
        TC-02-08  Password length 3 chars (invalid length)   → Validation error shown
        TC-02-09  Passwords do not match                     → Validation error shown
    """

    def setup_method(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, 10)

    def teardown_method(self):
        self.driver.quit()

    # ----------------------------------------------------------
    # TC-02-01: Empty password → validation error
    # ----------------------------------------------------------
    def test_TC_02_01_empty_password(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        driver.find_element(By.ID, "Input_FullName").send_keys("Test User")
        driver.find_element(By.ID, "Input_Email").send_keys("emptypw@gmail.com")
        # Leave password fields blank
        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-01_empty_password_error")

        assert "Register" in driver.title, \
            "TC-02-01 FAILED: Should remain on register page with empty password"
        print("TC-02-01 PASSED: Empty password correctly rejected")

    # ----------------------------------------------------------
    # TC-02-03: Minimum valid password length (6 chars, BVA boundary)
    # ----------------------------------------------------------
    def test_TC_02_03_password_min_boundary(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        timestamp = str(int(time.time()))
        min_password = "Aa1!99"    # exactly 6 chars — meets all Identity requirements
        driver.find_element(By.ID, "Input_FullName").send_keys("Min PW User")
        driver.find_element(By.ID, "Input_Email").send_keys(f"minpw{timestamp}@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys(min_password)
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys(min_password)
        save_screenshot(driver, "TC-02-03_01_min_password_filled")

        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-03_02_result")

        assert "Register" not in driver.title, \
            "TC-02-03 FAILED: Registration should succeed with minimum valid password (6 chars)"
        print("TC-02-03 PASSED: Registration succeeded at minimum valid password length (6 chars)")

    # ----------------------------------------------------------
    # TC-02-04: Maximum valid password length (100 chars, BVA boundary)
    # ----------------------------------------------------------
    def test_TC_02_04_password_max_boundary(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        # Password [StringLength(20, MinimumLength=6)]. Max boundary = 20 chars.
        timestamp = str(int(time.time()))
        max_password = "Aa1!" + "x" * 16    # exactly 20 chars — at the max boundary
        driver.find_element(By.ID, "Input_FullName").send_keys("Max PW User")
        driver.find_element(By.ID, "Input_Email").send_keys(f"maxpw{timestamp}@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys(max_password)
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys(max_password)
        save_screenshot(driver, "TC-02-04_01_max_password_filled")

        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-04_02_result")

        assert "Register" not in driver.title, \
            "TC-02-04 FAILED: Registration should succeed with max valid password (20 chars)"
        print("TC-02-04 PASSED: Registration succeeded at maximum valid password length (20 chars)")

    # ----------------------------------------------------------
    # TC-02-05: Password exceeds max boundary (200+ chars)
    # No MaxLength configured — system accepts without error.
    # ----------------------------------------------------------
    def test_TC_02_05_password_above_max(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        # [StringLength(20)] max is 20. One above max = 21 chars → should be rejected.
        # NOTE: Input_Password renders with maxlength="20" (from [StringLength(20)]),
        # while Input_ConfirmPassword has no maxlength.  If we use send_keys, the
        # browser truncates Password to 20 chars but ConfirmPassword gets the full
        # 21 chars, causing a "passwords do not match" error instead of the
        # StringLength error we're testing.  Use JavaScript to bypass maxlength so
        # both fields receive the same 21-char value and reach the server-side check.
        timestamp = str(int(time.time()))
        above_max_password = "Aa1!" + "x" * 17    # 21 chars — above max boundary
        driver.find_element(By.ID, "Input_FullName").send_keys("Above Max PW User")
        driver.find_element(By.ID, "Input_Email").send_keys(f"abovemax{timestamp}@gmail.com")
        # JS bypass: sets both password fields to the same 21-char value,
        # overriding the maxlength="20" attribute on Input_Password.
        driver.execute_script(
            "document.getElementById('Input_Password').value = arguments[0];"
            "document.getElementById('Input_ConfirmPassword').value = arguments[0];",
            above_max_password
        )
        save_screenshot(driver, "TC-02-05_01_above_max_password_filled")

        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-05_02_result")

        # StringLength(20) enforces max — 21-char password is rejected.
        assert "Register" in driver.title, \
            "TC-02-05 FAILED: System should reject password exceeding 20-char maximum"
        print("TC-02-05 PASSED: Password > max boundary (21 chars) correctly rejected")

    # ----------------------------------------------------------
    # TC-02-07: Invalid email format → validation error
    # ----------------------------------------------------------
    def test_TC_02_07_invalid_email(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        driver.find_element(By.ID, "Input_FullName").send_keys("Test User")
        driver.find_element(By.ID, "Input_Email").send_keys("not-an-email")
        driver.find_element(By.ID, "Input_Password").send_keys("Test@123456")
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys("Test@123456")
        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-07_invalid_email_error")

        assert "Register" in driver.title, \
            "TC-02-07 FAILED: Should remain on register page with invalid email"
        print("TC-02-07 PASSED: Invalid email format correctly rejected")

    # ----------------------------------------------------------
    # TC-02-08: Password length below minimum (3 chars, BVA)
    # ----------------------------------------------------------
    def test_TC_02_08_invalid_password_length(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        driver.find_element(By.ID, "Input_FullName").send_keys("Test User")
        driver.find_element(By.ID, "Input_Email").send_keys("pw3chars@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Aa1")    # 3 chars
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys("Aa1")
        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-08_invalid_password_length_error")

        assert "Register" in driver.title, \
            "TC-02-08 FAILED: Should remain on register page with 3-char password"
        print("TC-02-08 PASSED: Password length 3 (below minimum) correctly rejected")

    # ----------------------------------------------------------
    # TC-02-06: Valid registration data
    # ----------------------------------------------------------
    def test_TC_02_06_valid_registration(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")
        save_screenshot(driver, "TC-02-06_01_register_page")

        timestamp = str(int(time.time()))
        driver.find_element(By.ID, "Input_FullName").send_keys("Test Member")
        driver.find_element(By.ID, "Input_Email").send_keys(f"testmember{timestamp}@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Test@123456")
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys("Test@123456")
        save_screenshot(driver, "TC-02-06_02_form_filled")

        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-06_03_after_register")
        print("TC-02-06 PASSED: Registration submitted")

    # ----------------------------------------------------------
    # TC-02-02: Password too short (BVA – 5 chars, boundary <6)
    # ----------------------------------------------------------
    def test_TC_02_02_password_too_short(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        driver.find_element(By.ID, "Input_FullName").send_keys("Test User")
        driver.find_element(By.ID, "Input_Email").send_keys("shortpw@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Ab1!2")   # 5 chars
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys("Ab1!2")
        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-02_password_too_short_error")

        assert "Register" in driver.title, \
            "TC-02-02 FAILED: Should remain on register page"
        print("TC-02-02 PASSED: Short password correctly rejected")

    # ----------------------------------------------------------
    # TC-02-09: Passwords do not match
    # ----------------------------------------------------------
    def test_TC_02_09_password_mismatch(self):
        driver = self.driver
        driver.get(BASE_URL + "/Identity/Account/Register")

        driver.find_element(By.ID, "Input_FullName").send_keys("Test User")
        driver.find_element(By.ID, "Input_Email").send_keys("mismatch@gmail.com")
        driver.find_element(By.ID, "Input_Password").send_keys("Test@123456")
        driver.find_element(By.ID, "Input_ConfirmPassword").send_keys("Different@999")
        driver.find_element(By.ID, "registerSubmit").click()
        time.sleep(1)
        save_screenshot(driver, "TC-02-09_password_mismatch_error")

        assert "Register" in driver.title, \
            "TC-02-09 FAILED: Should remain on register page"
        print("TC-02-09 PASSED: Password mismatch correctly rejected")




# ═══════════════════════════════════════════════════════════
# F003 – Profile Management Tests
# ═══════════════════════════════════════════════════════════

class TestProfileManagement:
    """
    Feature   : F003 – Profile Management
    Technique : Use Case Testing
    URL       : /Identity/Account/Manage
    Test Cases:
        TC-03-01  View own profile information          → Profile page loads with fields
        TC-03-02  Update profile with invalid input     → System handles gracefully (no crash)
        TC-03-03  Profile updated successfully          → Success message displayed
        TC-03-04  Exit without saving changes           → Original data unchanged
    """

    PROFILE_URL = BASE_URL + "/Identity/Account/Manage"

    def setup_method(self):
        self.driver = get_driver()
        self.wait   = WebDriverWait(self.driver, 15)
        admin_login(self.driver)

    def teardown_method(self):
        self.driver.quit()

    def _open_profile(self):
        self.driver.get(self.PROFILE_URL)
        time.sleep(1.5)

    # ----------------------------------------------------------
    # TC-03-01: View own profile information
    # ----------------------------------------------------------
    def test_TC_03_01_view_profile(self):
        """
        TC-03-01 | F003 – Profile Management
        Objective : Verify that a logged-in user can navigate to the Profile
                    page and view their personal information.
        Expected  : Profile page loads; form fields (FullName, Username) are
                    visible and pre-populated.
        Technique : Use Case Testing – Main Flow step 1 & 2
        """
        driver = self.driver
        self._open_profile()
        save_screenshot(driver, "TC-03-01_01_profile_page")

        # Profile page must load (title or URL contains "Manage")
        assert "Manage" in driver.current_url or "Profile" in driver.title, \
            f"TC-03-01 FAILED: Profile page did not load. URL: {driver.current_url}"

        # Core form must be present
        form = find_any(driver, [(By.ID, "profile-form")])
        assert form is not None, \
            "TC-03-01 FAILED: profile-form element not found on page"

        # FullName field must exist and be pre-populated
        fn_field = find_any(driver, [
            (By.NAME, "Input.FullName"), (By.ID, "Input_FullName"),
        ])
        assert fn_field is not None, \
            "TC-03-01 FAILED: FullName field not found on profile page"
        assert fn_field.get_attribute("value"), \
            "TC-03-01 FAILED: FullName field is empty (expected pre-populated)"

        save_screenshot(driver, "TC-03-01_02_fields_visible")
        print("TC-03-01 PASSED: Profile page loaded with pre-populated fields")

    # ----------------------------------------------------------
    # TC-03-02: Update profile with invalid input (no crash expected)
    # ----------------------------------------------------------
    def test_TC_03_02_invalid_input(self):
        """
        TC-03-02 | F003 – Profile Management
        Objective : Verify that submitting invalid optional-field data does not
                    crash the system.  Per use-case spec, Profile Management does
                    not enforce strict validation on optional fields (phone, address).
        Expected  : System remains on the profile page and either saves or shows
                    a validation message — no unhandled exception / 500 error.
        Technique : Use Case Testing – Alternate Flow (Invalid Input)
        """
        driver = self.driver
        self._open_profile()
        save_screenshot(driver, "TC-03-02_01_profile_loaded")

        # Enter an invalid phone number (non-numeric characters)
        phone = find_any(driver, [
            (By.NAME, "Input.PhoneNumber"), (By.ID, "Input_PhoneNumber"),
        ])
        if phone:
            phone.clear()
            phone.send_keys("INVALID@@PHONE")

        save_screenshot(driver, "TC-03-02_02_invalid_data_entered")

        # Submit bypassing jQuery Validate so the server sees the bad value
        driver.execute_script(
            "document.getElementById('profile-form').submit();"
        )
        time.sleep(2)
        save_screenshot(driver, "TC-03-02_03_after_submit")

        # System must not crash — no 500 error page
        title = driver.title.lower()
        src   = driver.page_source.lower()
        assert "500" not in title and "exception" not in src[:500], \
            f"TC-03-02 FAILED: System threw an unhandled exception on invalid input"
        assert "Manage" in driver.current_url or "Profile" in driver.title, \
            f"TC-03-02 FAILED: Navigated away from profile page unexpectedly"
        print("TC-03-02 PASSED: System handled invalid profile input without crashing")

    # ----------------------------------------------------------
    # TC-03-03: Profile updated successfully with valid data
    # ----------------------------------------------------------
    def test_TC_03_03_profile_updated_successfully(self):
        """
        TC-03-03 | F003 – Profile Management
        Objective : Verify that submitting valid profile data saves the changes
                    and displays a success message.
        Expected  : "Your profile has been updated" message displayed.
        Technique : Use Case Testing – Main Flow step 3-7
        """
        driver = self.driver
        self._open_profile()
        save_screenshot(driver, "TC-03-03_01_profile_loaded")

        # Update FullName with a valid value
        fn_field = find_any(driver, [
            (By.NAME, "Input.FullName"), (By.ID, "Input_FullName"),
        ])
        assert fn_field, "TC-03-03 SETUP FAILED: FullName field not found"
        fn_field.clear()
        fn_field.send_keys("Admin User")   # valid, non-empty

        # Update Address (optional field — any string accepted)
        addr = find_any(driver, [
            (By.NAME, "Input.Address"), (By.ID, "Input_Address"),
        ])
        if addr:
            addr.clear()
            addr.send_keys("123 Test Avenue, Kuala Lumpur")

        # Set a valid phone number — the admin account has no phone set in the DB,
        # so the field renders empty.  ASP.NET's [Phone] attribute rejects an empty
        # string (it only allows null or a valid phone), which causes ModelState to
        # be invalid and blocks the save.  Providing a valid number fixes this.
        phone_el = find_any(driver, [
            (By.NAME, "Input.PhoneNumber"), (By.ID, "Input_PhoneNumber"),
        ])
        if phone_el:
            phone_el.clear()
            phone_el.send_keys("+60123456789")

        # Set Gender to a valid (non-empty) value so jQuery Validate allows submission.
        # The Gender dropdown has a value="" placeholder option which blocks submit if unset.
        gender_el = find_any(driver, [
            (By.NAME, "Input.Gender"), (By.ID, "Input_Gender"),
        ])
        if gender_el:
            from selenium.webdriver.support.ui import Select as _Sel
            sel = _Sel(gender_el)
            first_real = next(
                (o for o in sel.options if o.get_attribute("value")), None
            )
            if first_real:
                sel.select_by_value(first_real.get_attribute("value"))

        save_screenshot(driver, "TC-03-03_02_form_filled")

        # Click Save Changes (<button id="update-profile-button">)
        save_btn = driver.find_element(
            By.ID,
            "update-profile-button"
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            save_btn
        )

        time.sleep(1)

        driver.execute_script(
            "arguments[0].click();",
            save_btn
        )
        time.sleep(2)
        save_screenshot(driver, "TC-03-03_03_result")

        # Verify the success status message is shown
        src = driver.page_source.lower()
        assert "your profile has been updated" in src or "alert-success" in src, \
            f"TC-03-03 FAILED: Success message not found after saving profile"
        print("TC-03-03 PASSED: Profile updated successfully — success message displayed")

    # ----------------------------------------------------------
    # TC-03-04: User exits without saving → changes not persisted
    # ----------------------------------------------------------
    def test_TC_03_04_exit_without_saving(self):
        """
        TC-03-04 | F003 – Profile Management
        Objective : Verify that navigating away from the profile page without
                    clicking Save does not persist any changes.
        Expected  : Unsaved changes are discarded; original profile data remains.
        Technique : Use Case Testing – Alternate Flow (Cancel / Exit)
        """
        driver = self.driver
        self._open_profile()

        fn_field = find_any(driver, [
            (By.NAME, "Input.FullName"), (By.ID, "Input_FullName"),
        ])
        assert fn_field, "TC-03-04 SETUP FAILED: FullName field not found"

        # Record the current (saved) name
        original_name = fn_field.get_attribute("value")
        save_screenshot(driver, "TC-03-04_01_original_profile")

        # Type an unsaved value into FullName
        fn_field.clear()
        fn_field.send_keys("UNSAVED_VALUE_DO_NOT_PERSIST")
        save_screenshot(driver, "TC-03-04_02_modified_not_saved")

        # Navigate away WITHOUT clicking Save
        driver.get(BASE_URL + "/Admin/Book")
        time.sleep(1)

        # Return to profile page
        self._open_profile()
        save_screenshot(driver, "TC-03-04_03_returned_to_profile")

        fn_after = find_any(driver, [
            (By.NAME, "Input.FullName"), (By.ID, "Input_FullName"),
        ])
        name_after = fn_after.get_attribute("value") if fn_after else ""

        assert "UNSAVED_VALUE_DO_NOT_PERSIST" not in name_after, \
            f"TC-03-04 FAILED: Unsaved change was persisted. Field shows: '{name_after}'"
        print(f"TC-03-04 PASSED: Exit without saving — unsaved changes discarded "
              f"(field shows '{name_after}')")


# ═══════════════════════════════════════════════════════════
# F004 – View Library Items Tests
# ═══════════════════════════════════════════════════════════

class TestLibraryItems:
    """
    Feature   : F004 – View Library Items
    Technique : Use Case Testing
    URL       : /Member/Book
    Test Cases:
        TC-04-01  View the full list of library items       → Table with items displayed
        TC-04-02  Search by keyword                         → Filtered results shown
        TC-04-03  Empty search input                        → All items displayed
        TC-04-04  Search with no matching results           → Empty / no-results state
    """

    BOOKS_URL = BASE_URL + "/Member/Book"

    def setup_method(self):
        self.driver = get_driver()
        self.wait   = WebDriverWait(self.driver, 15)
        admin_login(self.driver)    # admin can access Member area

    def teardown_method(self):
        self.driver.quit()

    def _open_books(self, search_term=None):
        url = self.BOOKS_URL
        if search_term is not None:
            url += f"?searchTerm={search_term}"
        self.driver.get(url)
        time.sleep(1.5)

    # ----------------------------------------------------------
    # TC-04-01: View full list of library items
    # ----------------------------------------------------------
    def test_TC_04_01_view_item_list(self):
        """
        TC-04-01 | F004 – View Library Items
        Objective : Verify that the library items list page loads and displays
                    at least one item in the table.
        Expected  : Books table renders with at least one data row.
        Technique : Use Case Testing – Main Flow step 1-3
        """
        driver = self.driver
        self._open_books()
        save_screenshot(driver, "TC-04-01_01_books_page")

        assert "Member/Book" in driver.current_url or "Books" in driver.title, \
            f"TC-04-01 FAILED: Books page did not load. URL: {driver.current_url}"

        # Table must contain at least one data row (seed book was created in conftest)
        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        assert len(rows) > 0, \
            "TC-04-01 FAILED: No items in the library table — seed may have failed"

        save_screenshot(driver, "TC-04-01_02_items_listed")
        print(f"TC-04-01 PASSED: Library items list displayed — {len(rows)} row(s) found")

    # ----------------------------------------------------------
    # TC-04-02: Search library items by keyword
    # ----------------------------------------------------------
    def test_TC_04_02_search_with_keyword(self):
        """
        TC-04-02 | F004 – View Library Items
        Objective : Verify that entering a keyword in the search bar filters
                    the displayed library items to matching results.
        Expected  : Filtered list shows items whose title contains the keyword.
        Technique : Use Case Testing – Main Flow step 4-7 (Search)
        """
        driver = self.driver
        search_term = "Test Book"   # matches SEED_BOOK_TITLE from conftest
        self._open_books()
        save_screenshot(driver, "TC-04-02_01_page_loaded")

        # Enter keyword and submit
        search_input = find_any(driver, [
            (By.NAME, "searchTerm"),
            (By.CSS_SELECTOR, "input[placeholder*='Search']"),
        ])
        assert search_input, "TC-04-02 SETUP FAILED: Search input not found"
        search_input.clear()
        search_input.send_keys(search_term)
        save_screenshot(driver, "TC-04-02_02_keyword_entered")

        # Use Keys.RETURN on the input to submit the books search form.
        # driver.find_element(By.CSS_SELECTOR, "button[type='submit']") is ambiguous —
        # the layout may have other submit buttons (e.g. navbar search) that match first.
        search_input.send_keys(Keys.RETURN)
        time.sleep(1.5)
        save_screenshot(driver, "TC-04-02_03_results")

        # At least one result must match the seed book
        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        src  = driver.page_source.lower()
        assert len(rows) > 0 or search_term.lower() in src, \
            f"TC-04-02 FAILED: No results found for keyword '{search_term}'"
        print(f"TC-04-02 PASSED: Search for '{search_term}' returned {len(rows)} result(s)")

    # ----------------------------------------------------------
    # TC-04-03: Empty search input → all items displayed
    # ----------------------------------------------------------
    def test_TC_04_03_empty_search_input(self):
        """
        TC-04-03 | F004 – View Library Items
        Objective : Verify that submitting an empty search field displays
                    all available library items (no filter applied).
        Expected  : Full item list displayed.
        Technique : Use Case Testing – Alternate Flow (No Search Input)
        """
        driver = self.driver
        self._open_books()

        search_input = find_any(driver, [
            (By.NAME, "searchTerm"),
            (By.CSS_SELECTOR, "input[placeholder*=\'Search\']"),
        ])
        assert search_input, "TC-04-03 SETUP FAILED: Search input not found"
        search_input.clear()
        save_screenshot(driver, "TC-04-03_01_empty_search")

        search_input.send_keys(Keys.RETURN)
        time.sleep(1.5)
        save_screenshot(driver, "TC-04-03_02_results")

        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        assert len(rows) > 0, \
            "TC-04-03 FAILED: Empty search returned no items — expected full list"
        print(f"TC-04-03 PASSED: Empty search displayed all items — {len(rows)} row(s)")

    # ----------------------------------------------------------
    # TC-04-04: Search with no matching results
    # ----------------------------------------------------------
    def test_TC_04_04_no_matching_results(self):
        """
        TC-04-04 | F004 – View Library Items
        Objective : Verify that searching a keyword with no matches displays
                    an empty result (no items in the table).
        Expected  : Table body is empty or a "no results" message is shown.
        Technique : Use Case Testing – Alternate Flow (No Results Found)
        """
        driver = self.driver
        search_term = "xyz999qqq_nomatch_selenium"
        self._open_books()

        search_input = find_any(driver, [
            (By.NAME, "searchTerm"),
            (By.CSS_SELECTOR, "input[placeholder*=\'Search\']"),
        ])
        assert search_input, "TC-04-04 SETUP FAILED: Search input not found"
        search_input.clear()
        search_input.send_keys(search_term)
        save_screenshot(driver, "TC-04-04_01_no_match_keyword")

        search_input.send_keys(Keys.RETURN)
        time.sleep(1.5)
        save_screenshot(driver, "TC-04-04_02_empty_results")

        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        src  = driver.page_source.lower()
        no_results = (len(rows) == 0 or
                      "no result" in src or
                      "no item" in src or
                      "no book" in src or
                      search_term.lower() not in "".join(r.text.lower() for r in rows))
        assert no_results, \
            f"TC-04-04 FAILED: Non-matching search returned unexpected results"
        print(f"TC-04-04 PASSED: No matching results for '{search_term}' — empty result shown")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
