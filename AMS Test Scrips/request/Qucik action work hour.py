import time
from datetime import datetime, timedelta
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# ✅ Auto-install matching ChromeDriver
chromedriver_autoinstaller.install()


def js_click(driver, el):
    """Scroll into view & click safely via JavaScript (works for SVG/path)."""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    driver.execute_script("arguments[0].click();", el)


def wait_for_date_update(wait, field_name, expected_day):
    """Wait until input value for given name reflects expected day."""
    wait.until(
        lambda d: str(expected_day) in d.find_element(By.NAME, field_name).get_attribute("value")
    )


def pick_date(driver, wait, calendar_xpath, day_number, field_name):
    """Open a calendar icon, pick the specified day, and verify update."""
    try:
        icon = wait.until(EC.element_to_be_clickable((By.XPATH, calendar_xpath)))
        js_click(driver, icon)
        print(f"📅 Calendar opened for {field_name}.")

        # Wait for date buttons to appear
        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "button.rdp-day_button")))

        # Click the correct date
        date_xpath = f"//button[contains(@class,'rdp-day_button') and normalize-space(text())='{day_number}']"
        btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
        js_click(driver, btn)
        print(f"✅ Selected {field_name}: {day_number}")

        # Wait until field updates
        wait_for_date_update(wait, field_name, day_number)
        print(f"✅ {field_name} field updated successfully.")
        time.sleep(0.8)

    except Exception as e:
        print(f"⚠️ {field_name.capitalize()} selection failed: {e}")
        raise


def test_working_hours_request():
    print("🚀 Starting AMS Working Hours Request Automation...")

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
        print("✅ Navigated to Requests section.")
        time.sleep(1)

        work_hours_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[1]/div/div[3]/a"))
        )
        js_click(driver, work_hours_link)
        print("✅ Opened Working Hours Requests page.")
        time.sleep(2)

        # Step 3️⃣ Click + New Request
        new_request = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span"))
        )
        js_click(driver, new_request)
        print("✅ New Request form opened.")
        time.sleep(1.5)

        # Step 4️⃣ Select 'Default' tab
        default_tab = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/div/div[1]/button"))
        )
        js_click(driver, default_tab)
        print("✅ 'Default' tab selected.")
        time.sleep(0.8)

        # Step 5️⃣ Select Quick Action (Late Shift)
        quick_action = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[3]/div/div/div/div/div[1]/div/button[3]/p"))
        )
        js_click(driver, quick_action)
        print("✅ Quick Action selected: Late Shift (12 PM – 8 PM).")
        time.sleep(1)

        # ✅ Step 6️⃣ Start / End Date logic (perfect weekend skip)
        def get_next_working_day(date):
            """Return the next working day (Mon–Fri)."""
            while date.weekday() >= 5:  # 5=Sat, 6=Sun
                date += timedelta(days=1)
            return date

        def add_working_days(start_date, num_days):
            """Add num_days working days, skipping weekends."""
            date = start_date
            added = 0
            while added < num_days:
                date += timedelta(days=1)
                if date.weekday() < 5:  # Mon–Fri
                    added += 1
            return date

        # Always base on *today’s local date*
        today = datetime.now()
        print(f"🕒 Today is {today.strftime('%A, %d %B %Y')}")

        # If today is Fri → next working day = Mon
        start_date = get_next_working_day(today + timedelta(days=1))
        end_date = add_working_days(start_date, 3)

        start_day = start_date.day
        end_day = end_date.day

        print(f"📅 Start Date: {start_date.strftime('%A %d %b')}")
        print(f"📅 End Date:   {end_date.strftime('%A %d %b')}")

        # Start / End date calendar XPaths
        start_icon_xpath = "/html/body/div[3]/div[3]/div/div/div/div/div[4]/div/div[1]/div[2]/div"
        end_icon_xpath = "/html/body/div[3]/div[3]/div/div/div/div/div[4]/div/div[3]/div[2]/div"

        pick_date(driver, wait, start_icon_xpath, start_day, "start_date")
        pick_date(driver, wait, end_icon_xpath, end_day, "end_date")

        # Step 7️⃣ Submit
        submit_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Submit']"))
        )
        js_click(driver, submit_btn)
        print("✅ Submit clicked.")

        # Step 8️⃣ Confirmation
        try:
            success_msg = wait.until(
                EC.presence_of_element_located((
                    By.XPATH, "//*[contains(text(),'successfully') or contains(text(),'submitted')]"
                ))
            )
            print(f"🎯 Success: {success_msg.text}")
        except:
            print("⚠️ No success message detected — verify manually.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")

    finally:
        print("🔻 Closing browser in 5s...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_working_hours_request()
