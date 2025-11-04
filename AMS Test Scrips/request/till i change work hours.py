import time
import subprocess
import re
import os
from datetime import datetime, timedelta
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains


# === Auto-match ChromeDriver version ===
def ensure_chromedriver_matches():
    """Ensure ChromeDriver matches the installed Chrome version."""
    try:
        chrome_version_output = subprocess.check_output(
            r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
            shell=True, text=True
        )
        match = re.search(r"(\d+)\.(\d+)\.(\d+)\.(\d+)", chrome_version_output)
        if match:
            chrome_major = match.group(1)
            print(f"🧩 Detected Chrome version: {chrome_major}")
        else:
            chrome_major = None

        cache_root = os.path.dirname(chromedriver_autoinstaller.__file__)
        for folder in os.listdir(cache_root):
            if folder.isdigit() and folder != (chrome_major or ""):
                old_path = os.path.join(cache_root, folder)
                try:
                    import shutil
                    shutil.rmtree(old_path)
                    print(f"🧹 Removed old driver folder: {old_path}")
                except Exception:
                    pass

        if chrome_major:
            os.environ["CHROMEDRIVER_VERSION"] = chrome_major

        path = chromedriver_autoinstaller.install()
        print(f"✅ ChromeDriver installed and ready at: {path}")

    except Exception as e:
        print(f"⚠️ Could not match ChromeDriver automatically: {e}")
        chromedriver_autoinstaller.install()


# ✅ Ensure correct ChromeDriver before browser launch
ensure_chromedriver_matches()


def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    driver.execute_script("arguments[0].click();", el)


def wait_for_date_update(wait, field_name, expected_day):
    wait.until(lambda d: str(expected_day) in d.find_element(By.NAME, field_name).get_attribute("value"))


def pick_date(driver, wait, calendar_xpath, day_number, field_name):
    try:
        icon = wait.until(EC.element_to_be_clickable((By.XPATH, calendar_xpath)))
        js_click(driver, icon)
        print(f"📅 Calendar opened for {field_name}.")
        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "button.rdp-day_button")))

        date_xpath = f"//button[contains(@class,'rdp-day_button') and normalize-space(text())='{day_number}']"
        btn = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
        js_click(driver, btn)
        print(f"✅ Selected {field_name}: {day_number}")

        wait_for_date_update(wait, field_name, day_number)
        print(f"✅ {field_name} field updated successfully.")
        time.sleep(0.8)
    except Exception as e:
        print(f"⚠️ {field_name.capitalize()} selection failed: {e}")
        raise


def select_time(driver, wait, label_text, desired_time):
    """Open dropdown and select a time (auto scrolls inside container)."""
    import re
    try:
        button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, f"//button[.//label[normalize-space(text())='{label_text}']]")
            )
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", button)
        time.sleep(0.80)
        inner_div = button.find_element(
            By.XPATH, ".//div[contains(@class,'border-border') and contains(@class,'h-12')]"
        )

        def is_open():
            try:
                if button.get_attribute("aria-expanded") == "true":
                    return True
            except Exception:
                pass
            try:
                elems = driver.find_elements(By.XPATH, "//div[@role='menuitem' and normalize-space(text())!='']")
                return len(elems) > 0
            except Exception:
                return False

        def try_open():
            driver.execute_script("arguments[0].focus();", button)
            driver.execute_script("arguments[0].click();", button)
            time.sleep(0.35)
            if is_open(): return True

            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inner_div)
            driver.execute_script("arguments[0].click();", inner_div)
            time.sleep(0.35)
            if is_open(): return True

            try:
                ActionChains(driver).move_to_element(inner_div).click().perform()
                time.sleep(0.35)
                if is_open(): return True
            except Exception:
                pass

            try:
                w = inner_div.size.get("width", 60)
                h = inner_div.size.get("height", 24)
                ActionChains(driver).move_to_element_with_offset(inner_div, max(w - 10, 5), h // 2).click().perform()
                time.sleep(0.35)
                if is_open(): return True
            except Exception:
                pass
            return False

        opened = False
        for _ in range(3):
            if try_open():
                opened = True
                break
            print(f"🔁 Retrying open for '{label_text}'...")
            time.sleep(0.2)

        if not opened:
            raise Exception(f"Could not open dropdown for {label_text}")

        wait.until(EC.visibility_of_any_elements_located((By.XPATH, "//div[@role='menuitem']")))
        print(f"✅ Dropdown opened for '{label_text}'")

        candidates = [desired_time]
        no_leading = re.sub(r"^0(\d:)", r"\1", desired_time)
        if no_leading not in candidates:
            candidates.append(no_leading)

        def find_and_click():
            nodes = driver.find_elements(By.XPATH, "//div[@role='menuitem']")
            for node in nodes:
                try:
                    txt = node.text.strip().replace("\u00A0", " ")
                    if not txt or not node.is_displayed():
                        continue
                    if txt.lower() == desired_time.lower() or txt.lower() == no_leading.lower():
                        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", node)
                        time.sleep(0.15)
                        driver.execute_script("""
                            if (document.contains(arguments[0])) {
                                arguments[0].dispatchEvent(new MouseEvent('mousedown', {bubbles:true}));
                                arguments[0].dispatchEvent(new MouseEvent('mouseup', {bubbles:true}));
                                arguments[0].click();
                            }
                        """, node)
                        print(f"✅ Selected '{txt}' for '{label_text}' and dropdown closed automatically.")
                        return True
                except Exception:
                    continue
            return False

        def scroll_viewport(offset):
            driver.execute_script(f"""
                const visible = Array.from(document.querySelectorAll('div[role="menuitem"]'))
                    .find(el => el.offsetParent !== null);
                if (!visible) {{
                    window.scrollBy(0, {offset});
                    return;
                }}
                let scrollable = visible.parentElement;
                while (scrollable && getComputedStyle(scrollable).overflow !== 'auto') {{
                    scrollable = scrollable.parentElement;
                }}
                if (scrollable) {{
                    scrollable.scrollTop += {offset};
                    scrollable.dispatchEvent(new Event('scroll', {{bubbles:true}}));
                }} else {{
                    window.scrollBy(0, {offset});
                }}
            """)

        print(f"🔍 Searching for '{desired_time}' inside dropdown...")
        scroll_attempts = 0
        max_scrolls = 100
        offset = 250
        found = False
        direction = 1

        while scroll_attempts < max_scrolls:
            if find_and_click():
                found = True
                break

            scroll_viewport(offset * direction)
            time.sleep(0.15)
            scroll_attempts += 1

            if scroll_attempts == 40:
                print("🔄 Switching direction: now scrolling upward to search above.")
                direction = -1

        if not found:
            raise Exception(f"Could not locate '{desired_time}' after scanning up/down.")

    except Exception as e:
        print(f"❌ Failed to select {label_text} ({desired_time}): {e}")


def test_working_hours_request():
    print("🚀 Starting AMS Working Hours Request Automation...")

    options = Options()
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 25)

    try:
        driver.get("https://ams.whiteboxtech.net/#/auth/login")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))).send_keys("ams@whiteboxtech.net")
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']"))).send_keys("@Abc1234")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Login')]"))).click()
        print("✅ Logged in successfully.")
        time.sleep(2)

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

        new_request = wait.until(
            EC.element_to_be_clickable((By.XPATH, "/html/body/div/div/div[2]/div[3]/div/div[2]/div[1]/div/button/span"))
        )
        js_click(driver, new_request)
        print("✅ New Request form opened.")
        time.sleep(1.5)

        default_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/div/div[1]/button")))
        js_click(driver, default_tab)
        print("✅ 'Default' tab selected.")
        time.sleep(0.8)

        # 🕐 Time Selection
        select_time(driver, wait, "Check-in Time", "12:00 PM")
        select_time(driver, wait, "Check-out Time", "09:00 PM")

        # ✅ Enable "Until I change"
        try:
            until_checkbox = wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='checkbox' and contains(@class,'rounded-2xl')]"))
            )
            is_checked = driver.execute_script("return arguments[0].checked;", until_checkbox)
            if not is_checked:
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", until_checkbox)
                driver.execute_script("arguments[0].click();", until_checkbox)
                print("✅ 'Until I change' checkbox enabled.")
            else:
                print("☑️ 'Until I change' was already checked.")
        except Exception as e:
            print(f"⚠️ Could not toggle 'Until I change' checkbox: {e}")

        # 📅 Select only Start Date (since "Until I change" is checked)
        def get_next_working_day(date):
            while date.weekday() >= 5:
                date += timedelta(days=1)
            return date

        today = datetime.now()
        start_date = get_next_working_day(today + timedelta(days=1))
        start_day = start_date.day
        print(f"📅 Start: {start_date.strftime('%d %b')}")

        start_icon_xpath = "/html/body/div[3]/div[3]/div/div/div/div/div[4]/div/div[1]/div[2]/div"

        pick_date(driver, wait, start_icon_xpath, start_day, "start_date")
        print("✅ Only start date selected (since 'Until I change' is enabled).")

        # ✅ Reliable Submit click
        try:
            submit_btn = wait.until(EC.presence_of_element_located((By.XPATH, "//button[normalize-space()='Submit']")))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
            time.sleep(1)
            for i in range(3):
                try:
                    driver.execute_script("arguments[0].click();", submit_btn)
                    print("✅ Submit clicked.")
                    break
                except Exception:
                    print(f"🔁 Retry {i+1}: re-scrolling and retrying Submit click...")
                    driver.execute_script("window.scrollBy(0, 200);")
                    time.sleep(1)
            else:
                raise Exception("Submit button not clickable after retries.")
        except Exception as e:
            print(f"❌ Could not click Submit button: {e}")

        try:
            success_msg = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//*[contains(text(),'successfully') or contains(text(),'submitted')]")
                )
            )
            print(f"🎯 Success: {success_msg.text}")
        except:
            print("⚠️ No success message detected — verify manually.")

    except Exception as e:
        print(f"❌ Test Failed: {e}")
    finally:
        print("🔻 Closing browser in 5 s...")
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    test_working_hours_request()

