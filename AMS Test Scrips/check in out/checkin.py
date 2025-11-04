from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


class LoginPage:
    """Page Object for WhiteBox AMS Login Page"""
    URL = "https://ams.whiteboxtech.net/#/auth/login"

    EMAIL_INPUT = (By.XPATH, "//input[@type='text' or @name='email']")
    PASSWORD_INPUT = (By.XPATH, "//input[@type='password']")
    LOGIN_BUTTON = (By.XPATH, "//button[contains(text(),'Login')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def load(self):
        self.driver.get(self.URL)

    def login(self, email, password):
        email_box = self.wait.until(EC.presence_of_element_located(self.EMAIL_INPUT))
        email_box.clear()
        email_box.send_keys(email)

        password_box = self.wait.until(EC.presence_of_element_located(self.PASSWORD_INPUT))
        password_box.clear()
        password_box.send_keys(password)

        login_btn = self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON))
        login_btn.click()


class DashboardPage:
    """Page Object for Dashboard Page"""
    GREETING_TEXT = (By.XPATH, "//h1[contains(text(),'Good Day')]")
    CHECKIN_BUTTON = (By.XPATH, "//button[contains(text(),'Check in')]")
    STATUS_BADGE = (By.XPATH, "//span[contains(text(),'Checked In') or contains(text(),'Not Checked In')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def verify_dashboard_loaded(self):
        greeting = self.wait.until(EC.presence_of_element_located(self.GREETING_TEXT))
        assert "Good Day" in greeting.text, "❌ Dashboard not loaded properly"
        print("✅ Dashboard loaded successfully.")

    def check_in(self):
        checkin_btn = self.wait.until(EC.element_to_be_clickable(self.CHECKIN_BUTTON))
        checkin_btn.click()
        print("✅ Clicked Check-In button.")

    def verify_checkin_success(self):
        status = self.wait.until(EC.presence_of_element_located(self.STATUS_BADGE))
        print(f"✅ Attendance Status: {status.text}")


def test_login_and_checkin():
    driver = webdriver.Chrome()
    driver.maximize_window()
    login_page = LoginPage(driver)
    dashboard = DashboardPage(driver)

    try:
        # Step 1: Load Login Page
        login_page.load()

        # Step 2: Login
        login_page.login("ams@whiteboxtech.net", "@Abc1234")

        # Step 3: Verify Dashboard
        dashboard.verify_dashboard_loaded()

        # Step 4: Perform Check-in
        dashboard.check_in()

        # Step 5: Verify Check-in Status
        dashboard.verify_checkin_success()

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_login_and_checkin()
