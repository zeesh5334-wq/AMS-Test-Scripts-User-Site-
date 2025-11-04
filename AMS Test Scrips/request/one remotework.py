import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from datetime import datetime

# Auto-install ChromeDriver
chromedriver_autoinstaller.install()

def js_click(driver, el):
    """Safe JS click (works for hidden elements, SVGs, etc.)"""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    driver.execute_script("arguments[0].click();", el)

def test_remote_work_request():
    print("🚀 Starting AMS Remote Work Request Automation...")

    # ✅ Chrome setup
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 25)
    actions = ActionChains(driver)

    try:
        # Step 1️⃣ Login
        driver.get("https://ams.whiteboxtech.net/#/auth/login")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))).send_keys("ams@whiteboxtech.net")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']"))).send_keys("@Abc1234")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Login')]"))).click()
        print("✅ Logged in successfully.")
        time.sleep(2)

        # Step 2️⃣ Navigate → Requests → Remote Work

        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        js_click(driver, req_link)
        print("✅ Navigated to Requests section.")
        time.sleep(1.5)
        remote_request_option = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[1]/div/div[2]/a"))
        )
        js_click(driver, remote_request_option)
        print("✅ Navigated to Remote Work Requests section.")
        time.sleep(2)

        # Step 3️⃣ Click + New Request
        new_request_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span"))
        )
        js_click(driver, new_request_btn)
        print("✅ New Remote Work Request form opened.")
        time.sleep(2)

        # ==========================
        # Step 6️⃣ START DATE
        # ==========================
        try:
            print("📅 Opening Start Date calendar...")
            start_icon = wait.until(EC.element_to_be_clickable((
                By.XPATH,
                "//div[h1[text()='Start Date']]/div/div[@class='flex items-end justify-end pr-3']/svg"
            )))
            js_click(driver, start_icon)
            print("✅ Start Date calendar opened.")
            time.sleep(1)

            # Select today's date dynamically
            today = datetime.today().day
            start_date_btn = wait.until(EC.element_to_be_clickable((
                By.XPATH, f"//button[@class='rdp-day_button' and normalize-space(text())='{today}']"
            )))
            js_click(driver, start_date_btn)
            print(f"✅ Selected Start Date: {today}")
            time.sleep(1)

        except Exception as e:
            print(f"⚠️ Start Date selection failed: {e}")

      


        # Step 5️⃣ Enter Reason
        reason_box = wait.until(
            EC.presence_of_element_located((By.XPATH, "//textarea"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", reason_box)
        reason_text = "Requesting remote work due to personal tasks."
        reason_box.send_keys(reason_text)
        print(f"✅ Entered reason: '{reason_text}'")
        time.sleep(1)

       # Step 🔟 Submit
        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[4]/button[2]"))
        )
        js_click(driver, submit_button)
        print("✅ Submit clicked.")
        time.sleep(2)

        # 🧠 Step 11️⃣ Check for Validation Message
        try:
            validation_msg = wait.until(EC.presence_of_element_located((
                By.XPATH, "//*[contains(text(),'already applied') or contains(text(),'date range')]"
            )))
            print(f"⚠️ Validation Error: {validation_msg.text}")
            print("❌ Leave not submitted — duplicate leave for this date range.")
        except:
            try:
                success_msg = wait.until(EC.presence_of_element_located((
                    By.XPATH, "//*[contains(text(),'successfully') or contains(text(),'submitted')]"
                )))
                print(f"✅ Success: {success_msg.text}")
                print("🎯 Leave request submitted successfully!")
            except:
                print("⚠️ you have already applied for the work.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        print("🔻 Closing browser after short delay...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_remote_work_request()

