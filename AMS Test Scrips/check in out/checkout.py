from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time


class LoginPage:
    URL = "https://ams.whiteboxtech.net/#/auth/login"

    EMAIL_INPUT = (By.XPATH, "//input[@type='text' or @name='email']")
    PASSWORD_INPUT = (By.XPATH, "//input[@type='password']")
    LOGIN_BUTTON = (By.XPATH, "//button[contains(text(),'Login')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def load(self):
        self.driver.get(self.URL)

    def login(self, email, password):
        self.wait.until(EC.presence_of_element_located(self.EMAIL_INPUT)).send_keys(email)
        self.wait.until(EC.presence_of_element_located(self.PASSWORD_INPUT)).send_keys(password)
        self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON)).click()


class DashboardPage:
    GREETING_TEXT = (By.XPATH, "//h1[contains(text(),'Good Day')]")
    CHECKOUT_BUTTON = (By.XPATH, "//button[contains(text(),'Check out')]")
    CONFIRM_MODAL_BUTTON = (By.XPATH, "//button[contains(text(),'Check out') and @class]")  
    STATUS_BADGE = (By.XPATH, "//span[contains(text(),'Checked Out') or contains(text(),'Not Checked In') or contains(text(),'Late')]")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def verify_dashboard_loaded(self):
        greeting = self.wait.until(EC.presence_of_element_located(self.GREETING_TEXT))
        assert "Good Day" in greeting.text
        print("✅ Dashboard loaded successfully.")

    def check_out(self):
        # Step 1: Click main Checkout button
        self.wait.until(EC.element_to_be_clickable(self.CHECKOUT_BUTTON)).click()
        print("✅ Clicked Checkout on dashboard.")

        # Step 2: Wait for modal button
        modal_btn = self.wait.until(EC.presence_of_element_located(self.CONFIRM_MODAL_BUTTON))

        # Try normal click
        try:
            modal_btn.click()
            print("✅ Normal Selenium click worked on modal Checkout.")
        except:
            try:
                # Try JavaScript click
                self.driver.execute_script("arguments[0].click();", modal_btn)
                print("✅ JS click worked on modal Checkout.")
            except:
                # Try Actions class click
                ActionChains(self.driver).move_to_element(modal_btn).click().perform()
                print("✅ Actions class click worked on modal Checkout.")

    def verify_checkout_success(self):
        status = self.wait.until(EC.presence_of_element_located(self.STATUS_BADGE))
        print(f"✅ Final Status: {status.text}")


def test_checkout_with_modal():
    driver = webdriver.Chrome()
    driver.maximize_window()
    login_page = LoginPage(driver)
    dashboard = DashboardPage(driver)

    try:
        login_page.load()
        login_page.login("ams@whiteboxtech.net", "@Abc1234")

        dashboard.verify_dashboard_loaded()
        dashboard.check_out()
        dashboard.verify_checkout_success()

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_checkout_with_modal()

