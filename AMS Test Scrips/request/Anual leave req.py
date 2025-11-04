import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains

# Auto-install matching ChromeDriver
chromedriver_autoinstaller.install()

def test_full_leave_request_submission():
    print("🚀 Starting AMS Leave Request Full Automation...")

    # ✅ Chrome setup
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 30)
    actions = ActionChains(driver)

    try:
        # Step 1️⃣ Login
        driver.get("https://ams.whiteboxtech.net/#/auth/login")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))).send_keys("ams@whiteboxtech.net")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']"))).send_keys("@Abc1234")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Login')]"))).click()
        print("✅ Logged in successfully.")
        time.sleep(2)

        # Step 2️⃣ Navigate to Requests
        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        driver.execute_script("arguments[0].click();", req_link)
        print("✅ Navigated to Requests section.")
        time.sleep(2)

        # Step 3️⃣ Open Leave Requests
        leave_card = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests/leaves']")))
        driver.execute_script("arguments[0].click();", leave_card)
        print("✅ Opened Leave Requests page.")
        time.sleep(2)

        # Step 4️⃣ Click + New Request
        new_request = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//span[contains(text(),'New Request')]]")))
        driver.execute_script("arguments[0].click();", new_request)
        print("✅ New Request form opened.")
        time.sleep(2)

        # Step 5️⃣ Select Leave Type
        leave_type_dropdown = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[1]/div[2]"))
        )
        actions.move_to_element(leave_type_dropdown).click().perform()
        print("✅ Leave Type dropdown opened.")
        time.sleep(1)

        annual_option = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[4]/div/div/div/div/div[1]"))
        )
        driver.execute_script("arguments[0].click();", annual_option)
        print("✅ Selected 'Annual Leave'.")
        time.sleep(1)

        # Step 6️⃣ Select Substitute
        substitute_dropdown = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[4]/div[2]"))
        )
        actions.move_to_element(substitute_dropdown).click().perform()
        print("✅ Substitute dropdown opened.")
        time.sleep(1)

        substitute_option = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[4]/div/div/div/div/div[1]"))
        )
        driver.execute_script("arguments[0].click();", substitute_option)
        print("✅ Selected Substitute successfully.")
        time.sleep(1)

        # Step 7️⃣ Enter Reason
        reason_box = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[5]/textarea"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", reason_box)
        reason_text = "Applying annual leave due to personal commitment."
        reason_box.send_keys(reason_text)
        print(f"✅ Entered reason: '{reason_text}'")
        time.sleep(1)

        # Step 8️⃣ Click Submit button
        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[4]/button[2]"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
        driver.execute_script("arguments[0].click();", submit_button)
        print("✅ Submit button clicked successfully.")

        # Step 9️⃣ Optional – Wait for confirmation popup
        time.sleep(3)
        print("🎯 Leave request submitted successfully!")

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        print("🔻 Closing browser after short delay...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_full_leave_request_submission()
