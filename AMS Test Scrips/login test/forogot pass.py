from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


class ForgotPasswordPage:
    """Page Object for WhiteBox AMS Forgot Password Page"""

    URL = "https://ams.whiteboxtech.net/#/auth/forgot-password"

    # Locators
    EMAIL_INPUT = (By.XPATH, "//input[@type='text' or @name='email']")
    RESET_BUTTON = (By.XPATH, "//button[contains(text(),'Send Reset Link')]")
    BACK_TO_LOGIN = (By.XPATH, "//a[contains(text(),'Back to login')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def load(self):
        self.driver.get(self.URL)

    def request_password_reset(self, email):
        # Enter email
        email_box = self.wait.until(EC.presence_of_element_located(self.EMAIL_INPUT))
        email_box.clear()
        email_box.send_keys(email)

        # Click reset button
        reset_btn = self.wait.until(EC.element_to_be_clickable(self.RESET_BUTTON))
        reset_btn.click()


def test_forgot_password():
    driver = webdriver.Chrome()
    driver.maximize_window()
    forgot_page = ForgotPasswordPage(driver)

    try:
        # Step 1: Load Forgot Password page
        forgot_page.load()

        # Step 2: Submit email
        forgot_page.request_password_reset("ams@whiteboxtech.net")

        # Step 3: Verify notification appears
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//section[@aria-label='Notifications']")
            )
        )
        print("✅ Password reset request submitted successfully!")

    except Exception as e:
        print(f"❌ Forgot Password test failed: {e}")

    finally:
        time.sleep(3)
        driver.quit()


if __name__ == "__main__":
    test_forgot_password()
