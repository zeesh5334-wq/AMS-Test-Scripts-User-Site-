import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from datetime import datetime, timedelta

chromedriver_autoinstaller.install()

def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    try:
        driver.execute_script("arguments[0].click();", el)
    except Exception:
        driver.execute_script("arguments[0].parentNode.click();", el)

def dispatch_click(driver, el):
    driver.execute_script("""
        const evt = new MouseEvent('click', {bubbles:true,cancelable:true,view:window});
        arguments[0].dispatchEvent(evt);
    """, el)

def test_full_leave_request_submission():
    print("🚀 Starting AMS Leave Request Automation with Duplicate Check...")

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

        # Step 2️⃣ Requests → Leave Requests
        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        js_click(driver, req_link)
        print("✅ Navigated to Requests section.")
        time.sleep(1.5)

        leave_card = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests/leaves']")))
        js_click(driver, leave_card)
        print("✅ Opened Leave Requests page.")
        time.sleep(1.5)

        # Step 3️⃣ + New Request
        new_request = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[.//span[contains(text(),'New Request')]]")))
        js_click(driver, new_request)
        print("✅ New Request form opened.")
        time.sleep(2)

        # Step 4️⃣ Select Leave Type (Demise)
        leave_type_dropdown = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[1]/div[2]"))
        )
        actions.move_to_element(leave_type_dropdown).click().perform()
        print("✅ Leave Type dropdown opened.")
        time.sleep(1)

        demise_option = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[4]/div/div/div/div/div[3]"))
        )
        js_click(driver, demise_option)
        print("✅ Selected 'Demise Leave'.")
        time.sleep(1)

        # Step 5️⃣ Click 'Multiple Days'
        multiple_days_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[2]/div[2]/button"))
        )
        js_click(driver, multiple_days_button)
        print("✅ 'Multiple Days' option enabled.")
        time.sleep(1)

        # ==========================
        # Step 6️⃣ START DATE
        # ==========================
        try:
            print("📅 Opening Start Date calendar...")
            icons = wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "svg.lucide-calendar.cursor-pointer")
            ))
            dispatch_click(driver, icons[0])
            print("✅ Start Date calendar opened.")
            time.sleep(1)

            today = datetime.today().day
            start_date_btn = wait.until(EC.element_to_be_clickable((
                By.XPATH, f"//button[contains(@class,'rdp-day_button') and text()='{today}']"
            )))
            js_click(driver, start_date_btn)
            print(f"✅ Selected Start Date: {today}")
            time.sleep(1)
        except Exception as e:
            print(f"⚠️ Start Date selection failed: {e}")

        # ==========================
        # Step 7️⃣ END DATE (+2 days)
        # ==========================
        try:
            print("📅 Opening End Date calendar...")
            driver.execute_script("document.querySelectorAll('.rdp').forEach(p => p.style.display='none');")
            icons = wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "svg.lucide-calendar.cursor-pointer")
            ))
            if len(icons) < 2:
                raise Exception("End date icon not found.")
            dispatch_click(driver, icons[1])
            print("✅ End Date calendar opened.")
            time.sleep(1.5)

            end_date = datetime.today() + timedelta(days=2)
            print(f"📅 Trying End Date: {end_date.strftime('%A, %d %B %Y')}")

            for _ in range(5):
                try:
                    date_xpath = f"//button[contains(@class,'rdp-day_button') and text()='{end_date.day}']"
                    end_btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
                    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", end_btn)
                    driver.execute_script("arguments[0].click();", end_btn)
                    print(f"✅ Selected End Date: {end_date.strftime('%A, %d %B %Y')}")
                    break
                except Exception:
                    print(f"⚠️ {end_date.strftime('%A')} is disabled, trying next day...")
                    end_date += timedelta(days=1)
                    continue
            else:
                print("❌ Could not find valid working day for end date.")
            time.sleep(1)

        except Exception as e:
            print(f"⚠️ End Date selection failed: {e}")

        # Step 8️⃣ Select Substitute
        substitute_dropdown = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[4]/div[2]"))
        )
        actions.move_to_element(substitute_dropdown).click().perform()
        print("✅ Substitute dropdown opened.")
        time.sleep(1)

        substitute_option = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[4]/div/div/div/div/div[1]"))
        )
        js_click(driver, substitute_option)
        print("✅ Selected Substitute successfully.")
        time.sleep(1)

        # Step 9️⃣ Enter Reason
        reason_box = wait.until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div[3]/div[2]/div/div/div/form/div[5]/textarea"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", reason_box)
        reason_text = "Applying Demise Leave for 2 days (with duplicate check)."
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
                print("⚠️ No toast message detected — verify manually.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        print("🔻 Closing browser after short delay...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_full_leave_request_submission()






