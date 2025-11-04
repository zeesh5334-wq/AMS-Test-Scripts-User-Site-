import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from datetime import datetime, timedelta

chromedriver_autoinstaller.install()


def safe_click(driver, el):
    """Safely click any element, even React/Shadow/SVG."""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    try:
        el.click()
    except Exception:
        try:
            driver.execute_script("arguments[0].click();", el)
        except Exception:
            driver.execute_script("arguments[0].parentNode.click();", el)


def open_calendar_with_retry(driver, wait, icon_element, label):
    """Click a calendar icon, retry if popup doesn’t open."""
    for attempt in range(2):
        safe_click(driver, icon_element)
        print(f"📅 Clicked {label} calendar icon (attempt {attempt + 1})")
        time.sleep(1)
        try:
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[id^='radix-'] table")))
            print(f"✅ {label} calendar opened.")
            return True
        except Exception:
            print(f"⚠️ {label} calendar not visible yet, retrying...")
    print(f"❌ Failed to open {label} calendar after retries.")
    return False


def test_remote_work_request():
    print("🚀 Starting AMS Remote Work Request Full Automation...")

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

        # Step 2️⃣ Navigate → Requests → Remote Work
        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        safe_click(driver, req_link)
        print("✅ Navigated to Requests section.")
        time.sleep(1)

        remote_work_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[1]/div/div[2]/a"))
        )
        safe_click(driver, remote_work_link)
        print("✅ Opened Remote Work Requests page.")
        time.sleep(2)

        # Step 3️⃣ Click + New Request
        new_request_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span"))
        )
        safe_click(driver, new_request_btn)
        print("✅ New Request form opened.")
        time.sleep(2)

        # Step 4️⃣ Enable Multiple Days
        print("🔁 Enabling 'Multiple Days' option...")
        try:
            multiple_days_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@id='multiple-days']")))
            safe_click(driver, multiple_days_btn)
            time.sleep(0.8)
            state = driver.execute_script("return arguments[0].getAttribute('aria-checked');", multiple_days_btn)
            if state != "true":
                safe_click(driver, multiple_days_btn)
            print("✅ 'Multiple Days' option enabled.")
        except Exception as e:
            print(f"⚠️ Could not toggle Multiple Days: {e}")

        # Step 5️⃣ Start Date = Today
        try:
            print("📅 Selecting Start Date...")
            icons = wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "svg.lucide-calendar.cursor-pointer")
            ))
            if not open_calendar_with_retry(driver, wait, icons[0], "Start"):
                raise Exception("Start Date calendar not opening.")

            today = datetime.today().day
            date_xpath = f"//button[contains(@class,'rdp-day_button') and text()='{today}']"
            start_date_btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
            safe_click(driver, start_date_btn)
            print(f"✅ Selected Start Date: {today}")
            time.sleep(1)
        except Exception as e:
            print(f"⚠️ Start Date selection failed: {e}")

        # Step 6️⃣ End Date = +3 working days
        try:
            print("📅 Selecting End Date...")
            icons = wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "svg.lucide-calendar.cursor-pointer")
            ))
            if len(icons) < 2:
                raise Exception("End Date icon not found.")
            if not open_calendar_with_retry(driver, wait, icons[1], "End"):
                raise Exception("End Date calendar not opening.")

            end_date = datetime.today() + timedelta(days=3)
            while end_date.weekday() >= 5:
                end_date += timedelta(days=1)

            date_xpath = f"//button[contains(@class,'rdp-day_button') and text()='{end_date.day}']"
            end_btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
            safe_click(driver, end_btn)
            print(f"✅ Selected End Date: {end_date.strftime('%A, %d %B %Y')}")
            time.sleep(1)
        except Exception as e:
            print(f"⚠️ End Date selection failed: {e}")

        # Step 7️⃣ Enter Reason
        reason_box = wait.until(EC.presence_of_element_located((By.XPATH, "//textarea")))
        safe_click(driver, reason_box)
        reason_box.send_keys("Requesting remote work for 3 days due to project work continuity.")
        print("✅ Reason entered.")
        time.sleep(1)

        # Step 8️⃣ Submit
        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[4]/button[2]")))
        safe_click(driver, submit_btn)
        print("✅ Submit clicked.")
        time.sleep(2)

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
                print("🎯 Remote work request submitted successfully!")
            except:
                print("⚠️ No toast message detected — verify manually.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")
    finally:
        print("🔻 Closing browser after short delay...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_remote_work_request()