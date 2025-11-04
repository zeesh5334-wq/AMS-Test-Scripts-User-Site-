from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


class LoginPage:
    """Page Object for WhiteBox AMS Login Page"""

    URL = "https://ams.whiteboxtech.net/#/auth/login"

    # Locators
    EMAIL_INPUT = (By.XPATH, "//input[@type='text' or @name='email']")
    PASSWORD_INPUT = (By.XPATH, "//input[@type='password' or @name='password']")
    LOGIN_BUTTON = (By.XPATH, "//button[contains(text(),'Login')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def load(self):
        self.driver.get(self.URL)

    def login(self, email, password):
        # wait for email field
        email_box = self.wait.until(EC.presence_of_element_located(self.EMAIL_INPUT))
        email_box.clear()
        email_box.send_keys(email)

        # wait for password field
        password_box = self.wait.until(EC.presence_of_element_located(self.PASSWORD_INPUT))
        password_box.clear()
        password_box.send_keys(password)

        # click login
        login_btn = self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON))
        login_btn.click()


def test_login():
    driver = webdriver.Chrome()
    driver.maximize_window()
    login_page = LoginPage(driver)

    try:
        login_page.load()
        login_page.login("ams@whiteboxtech.nety", "@Abs123")

        # ✅ Assert dashboard or some known element after login
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//h1[contains(text(),'Dashboard')]"))
        )
        print("✅ Login successful, Dashboard loaded")

    except Exception as e:
        print(f"❌ Login test failed: {e}")

    finally:
        time.sleep(10)
        driver.quit()


if __name__ == "__main__":
    test_login()
