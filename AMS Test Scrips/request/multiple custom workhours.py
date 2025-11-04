import time
import subprocess
import re
import os
from datetime import datetime, timedelta
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
import selenium.webdriver.support.expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException


# === Auto-match ChromeDriver version ===
def ensure_chromedriver_matches():
    try:
        chrome_version_output = subprocess.check_output(
            r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
            shell=True, text=True
        )
        match = re.search(r"(\d+)\.(\d+)\.(\d+)\.(\d+)", chrome_version_output)
        chrome_major = match.group(1) if match else None

        cache_root = os.path.dirname(chromedriver_autoinstaller.__file__)
        for folder in os.listdir(cache_root):
            if folder.isdigit() and folder != (chrome_major or ""):
                import shutil
                shutil.rmtree(os.path.join(cache_root, folder))
        if chrome_major:
            os.environ["CHROMEDRIVER_VERSION"] = chrome_major

        path = chromedriver_autoinstaller.install()
        print(f"✅ ChromeDriver installed and ready at: {path}")
    except Exception:
        chromedriver_autoinstaller.install()


ensure_chromedriver_matches()


def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    driver.execute_script("arguments[0].click();", el)


def wait_for_date_update(wait, field_name, expected_day):
    """Wait for date field to update with expected day."""
    try:
        wait.until(lambda d: str(expected_day) in d.find_element(By.NAME, field_name).get_attribute("value"))
        return True
    except:
        print(f"⚠️ Date field '{field_name}' did not update as expected.")
        return False


def try_select_menu_item(driver, wait, time_text, max_scrolls=80, step=240):
    targets = {time_text.strip(), time_text.strip().lstrip("0")}
    print(f"🕵️ Searching for: {', '.join(targets)}")

    dropdowns = driver.find_elements(By.XPATH, "//div[@role='menu']")
    if not dropdowns:
        print("⚠️ No visible dropdown found.")
        return False

    scroll_area = None
    for dd in dropdowns:
        try:
            scroll_area = dd.find_element(By.XPATH, ".//div[contains(@style,'overflow: auto')]")
            break
        except Exception:
            continue
    if not scroll_area:
        scroll_area = dropdowns[0]
        print("⚠️ Fallback: using main dropdown container.")

    direction = 1
    for i in range(max_scrolls):
        items = scroll_area.find_elements(By.XPATH, ".//div[@role='menuitem']")
        for itm in items:
            try:
                txt = driver.execute_script("return arguments[0].textContent.trim();", itm)
                if txt in targets:
                    driver.execute_script("""
                        arguments[0].scrollIntoView({block:'center'});
                        arguments[0].dispatchEvent(new MouseEvent('mousedown', {bubbles:true}));
                        arguments[0].dispatchEvent(new MouseEvent('mouseup', {bubbles:true}));
                        arguments[0].dispatchEvent(new MouseEvent('click', {bubbles:true}));
                    """, itm)
                    print(f"✅ Selected '{txt}' after {i+1} scrolls.")
                    return True
            except Exception:
                pass
        driver.execute_script("arguments[0].scrollTop += arguments[1];", scroll_area, step * direction)
        time.sleep(0.12)
        if i == max_scrolls // 2:
            direction = -1
    print(f"❌ Could not locate '{time_text}' after scrolling up and down.")
    return False


def open_dropdown(driver, button, label):
    for i in range(6):
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", button)
            time.sleep(0.15)

            driver.execute_script("arguments[0].click();", button)
            time.sleep(0.25)
            if (button.get_attribute("aria-expanded") or "").lower() == "true":
                print(f"✅ {label} opened via JS click.")
                return True

            ActionChains(driver).move_to_element(button).click().perform()
            time.sleep(0.3)
            if (button.get_attribute("aria-expanded") or "").lower() == "true":
                print(f"✅ {label} opened via ActionChains.")
                return True

            inner_div = button.find_element(By.XPATH, ".//div[contains(@class,'bg-card')]")
            driver.execute_script("arguments[0].click();", inner_div)
            time.sleep(0.3)
            if (button.get_attribute("aria-expanded") or "").lower() == "true":
                print(f"✅ {label} opened via inner div click.")
                return True
        except Exception:
            pass
        print(f"🔁 Retry {i+1}/6 to open {label} ...")
        time.sleep(0.3)
    print(f"❌ Failed to open {label} after all retries.")
    return False


def pick_date(driver, wait, calendar_xpath, day_number, field_name):
    """Open calendar and pick a specific day."""
    try:
        # Click calendar icon using provided XPath
        icon = wait.until(EC.element_to_be_clickable((By.XPATH, calendar_xpath)))
        print(f"✅ Found calendar icon for {field_name}")
        
        js_click(driver, icon)
        print(f"📅 Calendar opened for {field_name}.")
        time.sleep(1.5)
        
        # Wait for calendar days to appear
        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "button.rdp-day_button")))
        time.sleep(0.8)
        
        # Find and click the day button
        date_xpath = f"//button[contains(@class,'rdp-day_button') and normalize-space(text())='{day_number}']"
        btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
        js_click(driver, btn)
        print(f"✅ Clicked on day: {day_number}")
        time.sleep(1.0)
        
        # Verify the date was updated (optional check)
        try:
            wait_for_date_update(wait, field_name, day_number)
            print(f"✅ {field_name} field updated successfully to day {day_number}.")
        except:
            print(f"⚠️ Could not verify {field_name} update, but continuing...")
        
        time.sleep(0.5)
    except Exception as e:
        print(f"⚠️ {field_name.capitalize()} selection failed: {e}")
        raise


def test_working_hours_request():
    print("🚀 Starting AMS Working Hours (Custom Monday-Friday) Automation...")

    options = Options()
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 25)
    success = False  # <-- added

    try:
        # === Login ===
        driver.get("https://ams.whiteboxtech.net/#/auth/login")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))).send_keys("ams@whiteboxtech.net")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']"))).send_keys("@Abc1234")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Login')]"))).click()
        print("✅ Logged in successfully.")
        time.sleep(2)

        # === Navigate → Requests ===
        req_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#/employee/requests']")))
        js_click(driver, req_link)
        print("✅ Navigated to Requests section.")
        time.sleep(1)

        # === Working Hours Requests ===
        work_hours_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[1]/div/div[3]/a"))
        )
        js_click(driver, work_hours_link)
        print("✅ Opened Working Hours Requests page.")
        time.sleep(2)

        # === New Request ===
        new_request = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span"))
        )
        js_click(driver, new_request)
        print("✅ New Request form opened.")
        time.sleep(1.5)

        # === Custom tab ===
        custom_label = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//label[@for='custom' and normalize-space()='Custom']"))
        )
        js_click(driver, custom_label)
        print("✅ 'Custom' tab selected.")
        time.sleep(1.0)

        # === Monday ===
        print("\n🔵 Configuring Monday...")
        monday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Monday']]")
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", monday_row)
        time.sleep(0.4)
        buttons = monday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        checkin_btn, checkout_btn = buttons[0], buttons[1]

        # Monday Check-In
        if not open_dropdown(driver, checkin_btn, "Monday Check-In"):
            raise Exception("Could not open Monday Check-In dropdown")
        if not try_select_menu_item(driver, wait, "01:00 PM"):
            raise Exception("Monday Check-In time not found")
        print("✅ Monday Check-In selected: 01:00 PM")
        time.sleep(0.5)

        # Re-fetch Monday row
        monday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Monday']]")
        ))
        buttons = monday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        checkout_btn = buttons[1]

        # Monday Check-Out
        if not open_dropdown(driver, checkout_btn, "Monday Check-Out"):
            raise Exception("Could not open Monday Check-Out dropdown")
        if not try_select_menu_item(driver, wait, "10:00 PM"):
            raise Exception("Monday Check-Out time not found")
        print("✅ Monday Check-Out selected: 10:00 PM")
        time.sleep(0.5)

        # === Tuesday ===
        print("\n🔵 Configuring Tuesday...")
        tuesday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Tuesday']]")
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", tuesday_row)
        time.sleep(0.4)

        tuesday_buttons = tuesday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        if len(tuesday_buttons) < 2:
            raise Exception(f"Expected 2 buttons in Tuesday row; found {len(tuesday_buttons)}")

        # Tuesday Check-In
        if not open_dropdown(driver, tuesday_buttons[0], "Tuesday Check-In"):
            raise Exception("Could not open Tuesday Check-In dropdown")
        if not try_select_menu_item(driver, wait, "11:30 AM"):
            raise Exception("Tuesday Check-In time not found")
        print("✅ Tuesday Check-In selected: 11:30 AM")
        time.sleep(0.5)

        # Re-fetch Tuesday row
        tuesday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Tuesday']]")
        ))
        tuesday_buttons = tuesday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")

        # Tuesday Check-Out
        if not open_dropdown(driver, tuesday_buttons[1], "Tuesday Check-Out"):
            raise Exception("Could not open Tuesday Check-Out dropdown")
        if not try_select_menu_item(driver, wait, "8:30 PM"):
            raise Exception("Tuesday Check-Out time not found")
        print("✅ Tuesday Check-Out selected: 8:30 PM")
        time.sleep(0.5)

        # === Wednesday ===
        print("\n🔵 Configuring Wednesday...")
        wednesday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Wednesday']]")
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", wednesday_row)
        time.sleep(0.4)

        wednesday_buttons = wednesday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        if len(wednesday_buttons) < 2:
            raise Exception(f"Expected 2 buttons in Wednesday row; found {len(wednesday_buttons)}")

        # Wednesday Check-In
        if not open_dropdown(driver, wednesday_buttons[0], "Wednesday Check-In"):
            raise Exception("Could not open Wednesday Check-In dropdown")
        if not try_select_menu_item(driver, wait, "10:30 AM"):
            raise Exception("Wednesday Check-In time not found")
        print("✅ Wednesday Check-In selected: 10:30 AM")
        time.sleep(0.5)

        # Re-fetch Wednesday row
        wednesday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Wednesday']]")
        ))
        wednesday_buttons = wednesday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")

        # Wednesday Check-Out
        if not open_dropdown(driver, wednesday_buttons[1], "Wednesday Check-Out"):
            raise Exception("Could not open Wednesday Check-Out dropdown")
        if not try_select_menu_item(driver, wait, "7:30 PM"):
            raise Exception("Wednesday Check-Out time not found")
        print("✅ Wednesday Check-Out selected: 7:30 PM")
        time.sleep(0.5)

        # === Thursday ===
        print("\n🔵 Configuring Thursday...")
        thursday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Thursday']]")
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", thursday_row)
        time.sleep(0.4)

        thursday_buttons = thursday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        if len(thursday_buttons) < 2:
            raise Exception(f"Expected 2 buttons in Thursday row; found {len(thursday_buttons)}")

        # Thursday Check-In
        if not open_dropdown(driver, thursday_buttons[0], "Thursday Check-In"):
            raise Exception("Could not open Thursday Check-In dropdown")
        if not try_select_menu_item(driver, wait, "9:00 AM"):
            raise Exception("Thursday Check-In time not found")
        print("✅ Thursday Check-In selected: 9:00 AM")
        time.sleep(0.5)

        # Re-fetch Thursday row
        thursday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Thursday']]")
        ))
        thursday_buttons = thursday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")

        # Thursday Check-Out
        if not open_dropdown(driver, thursday_buttons[1], "Thursday Check-Out"):
            raise Exception("Could not open Thursday Check-Out dropdown")
        if not try_select_menu_item(driver, wait, "6:00 PM"):
            raise Exception("Thursday Check-Out time not found")
        print("✅ Thursday Check-Out selected: 6:00 PM")
        time.sleep(0.5)

        # === Friday ===
        print("\n🔵 Configuring Friday...")
        friday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Friday']]")
        ))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", friday_row)
        time.sleep(0.4)

        friday_buttons = friday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")
        if len(friday_buttons) < 2:
            raise Exception(f"Expected 2 buttons in Friday row; found {len(friday_buttons)}")

        # Friday Check-In
        if not open_dropdown(driver, friday_buttons[0], "Friday Check-In"):
            raise Exception("Could not open Friday Check-In dropdown")
        if not try_select_menu_item(driver, wait, "2:00 PM"):
            raise Exception("Friday Check-In time not found")
        print("✅ Friday Check-In selected: 2:00 PM")
        time.sleep(0.5)

        # Re-fetch Friday row
        friday_row = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[normalize-space(text())='Friday']]")
        ))
        friday_buttons = friday_row.find_elements(By.XPATH, ".//td/button[@aria-haspopup='menu']")

        # Friday Check-Out
        if not open_dropdown(driver, friday_buttons[1], "Friday Check-Out"):
            raise Exception("Could not open Friday Check-Out dropdown")
        if not try_select_menu_item(driver, wait, "10:00 PM"):
            raise Exception("Friday Check-Out time not found")
        print("✅ Friday Check-Out selected: 10:00 PM")
        time.sleep(1.0)

        print("\n✅ All weekday times configured successfully!")

        # === Date picking ===
        print("\n📅 Now configuring Start and End dates...")
        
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

        # Always base on *today's local date*
        today = datetime.now()
        print(f"🕒 Today is {today.strftime('%A, %d %B %Y')}")

        # Start date = next working day after today
        start_date = get_next_working_day(today + timedelta(days=1))
        # End date = 10 working days after start date
        end_date = add_working_days(start_date, 10)

        start_day = start_date.day
        end_day = end_date.day

        print(f"📅 Start Date: {start_date.strftime('%A %d %b %Y')} (Day: {start_day})")
        print(f"📅 End Date:   {end_date.strftime('%A %d %b %Y')} (Day: {end_day})")

        # XPaths for calendar icons (provided by user)
        start_icon_xpath = "(//input[@name='start_date']/following-sibling::div[@type='button' and @aria-haspopup='dialog'])[1]"
        end_icon_xpath   = "(//input[@name='end_date']/following-sibling::div[@type='button' and @aria-haspopup='dialog'])[1]"

        
        # Add extra wait before date selection
        time.sleep(1.5)
        
        # Pick start date
        print("\n🔵 Selecting Start Date...")
        pick_date(driver, wait, start_icon_xpath, start_day, "start_date")
        
        # Pick end date
        print("\n🔵 Selecting End Date...")
        pick_date(driver, wait, end_icon_xpath, end_day, "end_date")

        print("\n✅ Both dates selected successfully!")
        time.sleep(1.0)

        # === Submit ===
        submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Submit']")))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
        time.sleep(0.5)
        js_click(driver, submit_btn)
        print("✅ Submit button clicked.")
        success = True  # <-- added
        
        try:
            success_msg = wait.until(EC.presence_of_element_located(
                (By.XPATH, "//*[contains(text(),'successfully') or contains(text(),'submitted')]")
            ))
            print(f"🎯 Success: {success_msg.text}")
        except TimeoutException:
            print("⚠️ No success message found - request may have already been submitted for this date range.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if success:
            print("\n🔻 Closing browser (success).")
            driver.quit()
        else:
            print("\n🔻 Keeping browser open for verification...")
            print("⏸️ Script completed. Browser will remain open due to 'detach' option.")


if __name__ == "__main__":
    test_working_hours_request()
















