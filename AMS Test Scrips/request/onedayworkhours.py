import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from datetime import datetime, timedelta

chromedriver_autoinstaller.install()

def js_click(driver, el):
    """Safe JS click (works for SVGs and hidden elements)."""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    driver.execute_script("arguments[0].click();", el)

def test_working_hours_request():
    print("🚀 Starting AMS Working Hours Request Automation...")

    # ✅ Chrome setup
    options = Options()
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 25)

    try:
        # Step 1️⃣ Login
        driver.get("https://ams.whiteboxtech.net/#/auth/login")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))).send_keys("ams@whiteboxtech.net")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']"))).send_keys("@Abc1234")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Login')]"))).click()
        print("✅ Logged in successfully.")
        time.sleep(2)

        # Step 2️⃣ Navigate → Requests → Working Hours
        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        js_click(driver, req_link)
        print("✅ Navigated to Requests hub.")
        time.sleep(1.5)

        workhours_link = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[1]/div/div[3]/a")
        ))
        js_click(driver, workhours_link)
        print("✅ Opened Working Hours Requests page.")
        time.sleep(2)

        # Step 3️⃣ Click + New Request
        new_request_btn = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span")
        ))
        js_click(driver, new_request_btn)
        print("✅ New Request form opened.")
        time.sleep(2)

        # Step 4️⃣ Select Quick Action “Standard”
        standard_action = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//button[contains(.,'Standard')]"
        )))
        js_click(driver, standard_action)
        print("✅ Selected Quick Action: Standard.")
        time.sleep(1.5)

        # ==========================
        # Step 7️⃣ Submit Request
        # ==========================
        submit_btn = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//button[contains(text(),'Submit')]"
        )))
        js_click(driver, submit_btn)
        print("✅ Submit clicked.")
        time.sleep(3)

        # Step 9️⃣ Validation or Success
        try:
            validation_msg = wait.until(EC.presence_of_element_located((
                By.XPATH, "//*[contains(text(),'already applied') or contains(text(),'date range')]"
            )))
            print(f"⚠️ Validation Error: {validation_msg.text}")
            print("❌ Request not submitted — Already Applied For This Date.")
        except:
            try:
                success_msg = wait.until(EC.presence_of_element_located((
                    By.XPATH, "//*[contains(text(),'successfully') or contains(text(),'submitted')]"
                )))
                print(f"✅ Success: {success_msg.text}")
                print("🎯  work hour request submitted successfully!")
            except:
                print("⚠️ No toast message detected — verify manually.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")
    finally:
        print("🔻 Closing browser after short delay...")
        time.sleep(5)
        driver.quit()



if __name__ == "__main__":
    test_working_hours_request()



