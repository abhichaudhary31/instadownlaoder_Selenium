import time
import os
import glob
import json
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium_stealth import stealth
from fake_useragent import UserAgent


def human_delay(min_delay=1, max_delay=3):
    """Add random human-like delay between actions."""
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)


def random_user_agent():
    """Return a random user agent string as fallback."""
    user_agents = [
        # Windows Chrome
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        # Mac Chrome
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        # Mac Safari
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
        # Windows Edge
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        # Windows Firefox
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"
    ]
    return random.choice(user_agents)


def setup_driver():
    """Set up and return a configured Chrome WebDriver with stealth mode and user agent rotation."""
    chrome_options = Options()
    
    # Generate a random User-Agent for rotation
    try:
        ua = UserAgent()
        user_agent = ua.random
        chrome_options.add_argument(f"--user-agent={user_agent}")
        print(f"🎭 Using User-Agent: {user_agent[:80]}...")
    except Exception as e:
        # Fallback to static user agent if fake_useragent fails
        fallback_user_agent = random_user_agent()
        chrome_options.add_argument(f"--user-agent={fallback_user_agent}")
        print(f"⚠️ Fake UserAgent failed, using fallback: {fallback_user_agent[:80]}...")
        print(f"   Error: {str(e)}")
    
    # Enhanced Chrome options for stealth mode
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--window-size=1366,768")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--allow-running-insecure-content")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--proxy-server='direct://'")
    chrome_options.add_argument("--proxy-bypass-list=*")
    chrome_options.add_argument("--disable-background-timer-throttling")
    chrome_options.add_argument("--disable-renderer-backgrounding")
    chrome_options.add_argument("--disable-backgrounding-occluded-windows")
    chrome_options.add_argument("--disable-features=TranslateUI")
    chrome_options.add_argument("--disable-ipc-flooding-protection")
    
    # Use system ChromeDriver
    driver = webdriver.Chrome(options=chrome_options)
    
    # Apply selenium-stealth to make detection harder
    try:
        stealth(driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                webdriver=False)  # Disables navigator.webdriver flag
        print("🥷 Stealth mode activated - anti-bot detection enabled")
    except Exception as e:
        print(f"⚠️ Warning: Could not activate stealth mode: {str(e)}")
        print("📝 Continuing without stealth mode...")
    
    # Execute script to remove webdriver property and add additional anti-detection
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    # Additional webdriver detection checks
    try:
        webdriver_status = driver.execute_script("return navigator.webdriver")
        if webdriver_status is None:
            print("✅ Navigator.webdriver successfully disabled")
        else:
            print(f"⚠️ Navigator.webdriver still detected: {webdriver_status}")
    except Exception as e:
        print(f"⚠️ Could not check webdriver status: {str(e)}")
    
    # Debug: Print browser information
    get_browser_info(driver)
    
    return driver


def get_browser_info(driver):
    """Get and display current browser information for debugging."""
    try:
        user_agent = driver.execute_script("return navigator.userAgent")
        webdriver_status = driver.execute_script("return navigator.webdriver")
        platform = driver.execute_script("return navigator.platform")
        vendor = driver.execute_script("return navigator.vendor")
        
        print("🔍 Browser Information:")
        print(f"   User-Agent: {user_agent[:100]}...")
        print(f"   Platform: {platform}")
        print(f"   Vendor: {vendor}")
        print(f"   WebDriver: {webdriver_status}")
        
        return {
            "user_agent": user_agent,
            "webdriver": webdriver_status,
            "platform": platform,
            "vendor": vendor
        }
    except Exception as e:
        print(f"⚠️ Could not get browser info: {str(e)}")
        return None


def get_session_file_path():
    """Get the path for storing session cookies."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, "instagram_session.json")


def save_session(driver):
    """Save current Instagram session cookies to file."""
    try:
        session_file = get_session_file_path()
        cookies = driver.get_cookies()
        
        session_data = {
            "cookies": cookies,
            "current_url": driver.current_url,
            "timestamp": time.time()
        }
        
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        print(f"✅ Session saved to: {session_file}")
        return True
        
    except Exception as e:
        print(f"⚠️ Warning: Could not save session: {str(e)}")
        return False


def load_session(driver):
    """Load Instagram session cookies from file."""
    try:
        session_file = get_session_file_path()
        
        if not os.path.exists(session_file):
            print("📝 No saved session found")
            return False
        
        with open(session_file, 'r') as f:
            session_data = json.load(f)
        
        # Check if session is not too old (24 hours)
        session_age = time.time() - session_data.get("timestamp", 0)
        if session_age > 24 * 60 * 60:  # 24 hours
            print("⏰ Saved session is too old (>24 hours), will need fresh login")
            os.remove(session_file)
            return False
        
        # Navigate to Instagram first
        driver.get("https://www.instagram.com/")
        time.sleep(2)
        
        # Load cookies
        for cookie in session_data["cookies"]:
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                print(f"⚠️ Warning: Could not load cookie {cookie.get('name', 'unknown')}: {str(e)}")
        
        # Refresh the page to apply cookies
        driver.refresh()
        time.sleep(3)
        
        print("🔄 Loaded saved session")
        return True
        
    except Exception as e:
        print(f"⚠️ Error loading session: {str(e)}")
        return False


def login_to_instagram(driver, username=None, password=None):
    """Login to Instagram with provided credentials."""
    print("🔐 Logging into Instagram...")
    
    try:
        # Use hardcoded credentials (same as main.py)
        if not username:
            username = "kaashkabhi"
        if not password:
            password = "GAme@@12"
        
        print(f"🔑 Using account: {username}")
        
        # Navigate to Instagram login page
        driver.get("https://www.instagram.com/accounts/login/?hl=en")
        
        # Wait for login form to load
        wait = WebDriverWait(driver, 15)
        
        # Accept cookies if present
        try:
            accept_cookies = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Accept All') or contains(text(), 'Allow')]")))
            accept_cookies.click()
            time.sleep(2)
            print("✅ Accepted cookies")
        except TimeoutException:
            print("📝 No cookie banner found or already accepted")
        
        # Find and fill username field
        print("📝 Entering username...")
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
        username_field.clear()
        human_delay(0.5, 1.5)  # Human-like delay before typing
        
        # Type username character by character with random delays
        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))  # Random typing speed
        
        human_delay(1, 2)  # Pause before moving to password
        
        # Find and fill password field
        print("🔒 Entering password...")
        password_field = driver.find_element(By.NAME, "password")
        password_field.clear()
        human_delay(0.5, 1.0)
        
        # Type password character by character with random delays
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.05, 0.15))  # Random typing speed
        
        human_delay(1, 2)  # Pause before clicking login
        
        # Click login button
        print("🚀 Clicking login button...")
        login_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        login_button.click()
        
        # Wait for login to complete
        time.sleep(8)
        
        # Handle "Save Login Info" popup
        try:
            not_now_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
            )
            not_now_button.click()
            time.sleep(2)
            print("✅ Dismissed 'Save Login Info' popup")
        except TimeoutException:
            print("📝 No 'Save Login Info' popup found")
        
        # Handle notifications popup
        try:
            not_now_notifications = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
            )
            not_now_notifications.click()
            time.sleep(2)
            print("✅ Dismissed notifications popup")
        except TimeoutException:
            print("📝 No notifications popup found")
        
        # Check if login was successful
        current_url = driver.current_url
        
        # Check for challenge page
        if "challenge" in current_url:
            print("⚠️ Instagram challenge detected. Please complete it manually...")
            input("Press Enter after completing the challenge...")
            time.sleep(3)
            current_url = driver.current_url
        
        # Verify login success
        if "instagram.com" in current_url and "login" not in current_url:
            print("🎉 Login successful!")
            
            # Save session for future use
            save_session(driver)
            
            return True
        else:
            print(f"❌ Login may have failed. Current URL: {current_url}")
            print("💡 Please check the browser window and complete login manually if needed.")
            
            # Give user a chance to complete login manually
            manual_completion = input("Did you complete login manually? (y/n): ").strip().lower()
            if manual_completion == 'y':
                save_session(driver)
                return True
            else:
                return False
        
    except Exception as e:
        print(f"❌ Login failed: {str(e)}")
        return False


def clear_saved_session():
    """Clear the saved Instagram session."""
    try:
        session_file = get_session_file_path()
        if os.path.exists(session_file):
            os.remove(session_file)
            print("✅ Saved session cleared")
            return True
        else:
            print("📝 No saved session to clear")
            return False
    except Exception as e:
        print(f"❌ Error clearing session: {str(e)}")
        return False


def check_login_status(driver):
    """Check if user is already logged into Instagram."""
    print("🔍 Checking Instagram login status...")
    
    try:
        # Go to Instagram home page
        driver.get("https://www.instagram.com/")
        time.sleep(5)  # Give more time for page to load
        
        # Check current URL - if we're redirected to login page, we're not logged in
        current_url = driver.current_url
        if "login" in current_url or "accounts/login" in current_url:
            print("❌ Not logged in - redirected to login page")
            return False
        
        # Look for specific logged-in indicators that are more reliable
        logged_in_indicators = [
            # Navigation bar items that only appear when logged in
            "//a[@aria-label='Home']",
            "//a[@aria-label='Search']", 
            "//a[@aria-label='Explore']",
            "//a[@aria-label='Reels']",
            "//a[@aria-label='Messages']",
            "//a[@aria-label='Create']",
            "//a[@aria-label='Activity']",
            "//a[@aria-label='Profile']"
        ]
        
        found_indicators = 0
        for indicator in logged_in_indicators:
            try:
                element = driver.find_element(By.XPATH, indicator)
                if element and element.is_displayed():
                    found_indicators += 1
                    print(f"   ✅ Found indicator: {indicator}")
            except:
                continue
        
        # We need at least 3 navigation indicators to be confident we're logged in
        if found_indicators >= 3:
            print(f"✅ Confirmed logged in! Found {found_indicators} navigation indicators")
            return True
        
        # Additional check: Look for the user's profile in top navigation
        try:
            profile_button = driver.find_element(By.XPATH, "//img[contains(@alt, 'profile picture')]")
            if profile_button and profile_button.is_displayed():
                print("✅ Found user profile picture in navigation - logged in!")
                return True
        except:
            pass
        
        # Final check: Look for the Create button which only appears when logged in
        try:
            create_button = driver.find_element(By.XPATH, "//div[contains(text(), 'Create')] | //span[contains(text(), 'Create')] | //svg[@aria-label='New post']")
            if create_button and create_button.is_displayed():
                print("✅ Found Create button - logged in!")
                return True
        except:
            pass
        
        print(f"❌ Not logged in - only found {found_indicators} indicators (need at least 3)")
        return False
        
    except Exception as e:
        print(f"❌ Error checking login status: {str(e)}")
        return False


def get_images_from_directory(directory_path):
    """Get all image files from the specified directory."""
    print(f"📁 Looking for images in: {directory_path}")
    
    if not os.path.exists(directory_path):
        print(f"❌ Directory not found: {directory_path}")
        print("💡 Creating directory for you...")
        try:
            os.makedirs(directory_path, exist_ok=True)
            print(f"✅ Created directory: {directory_path}")
            print("📝 The directory is empty. Please add some images to it.")
            print("💡 You can use main.py to download images from Instagram profiles first.")
        except Exception as e:
            print(f"❌ Could not create directory: {str(e)}")
        return []
    
    # Supported image extensions
    extensions = ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.webp', '*.JPG', '*.JPEG', '*.PNG']
    
    images = []
    for extension in extensions:
        pattern = os.path.join(directory_path, extension)
        images.extend(glob.glob(pattern))
    
    if images:
        print(f"📸 Found {len(images)} images:")
        for i, img in enumerate(images[:5]):  # Show first 5
            print(f"   {i+1}. {os.path.basename(img)}")
        if len(images) > 5:
            print(f"   ... and {len(images) - 5} more")
    else:
        print("❌ No images found in the directory")
        print("💡 You can use main.py to download images from Instagram profiles first.")
    
    return images


def click_create_button(driver):
    """Click the Create button to start creating a new post."""
    print("🎯 Looking for Create button...")
    
    wait = WebDriverWait(driver, 15)
    
    # Multiple selectors for the Create button
    create_selectors = [
        "//div[contains(text(), 'Create')]",
        "//span[contains(text(), 'Create')]",
        "//a[contains(text(), 'Create')]",
        "//button[contains(text(), 'Create')]",
        "//div[@role='button' and contains(text(), 'Create')]",
        "//svg[@aria-label='New post']",
        "//div[contains(@aria-label, 'New post')]",
        "//a[contains(@aria-label, 'New post')]"
    ]
    
    for selector in create_selectors:
        try:
            print(f"🔍 Trying selector: {selector}")
            element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
            human_delay(0.5, 1.5)  # Human-like delay before clicking
            element.click()
            print("✅ Successfully clicked Create button!")
            human_delay(2, 4)  # Wait for dialog to load
            return True
        except TimeoutException:
            print(f"   ⏭️ Selector not found: {selector}")
            continue
        except Exception as e:
            print(f"   ⚠️ Error with selector: {str(e)}")
            continue
    
    print("❌ Could not find Create button")
    return False


def click_post_button(driver):
    """Click the Post button to create a text post instead of selecting from computer."""
    print("🎯 Looking for Post button...")
    
    wait = WebDriverWait(driver, 15)
    
    # Multiple selectors for the Post button that appears after clicking Create
    post_selectors = [
        "//div[contains(text(), 'Post')]",
        "//span[contains(text(), 'Post')]",
        "//button[contains(text(), 'Post')]",
        "//div[@role='button' and contains(text(), 'Post')]",
        "//a[contains(text(), 'Post')]"
    ]
    
    for selector in post_selectors:
        try:
            print(f"🔍 Trying selector: {selector}")
            element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
            human_delay(0.5, 1.5)  # Human-like delay before clicking
            element.click()
            print("✅ Successfully clicked Post button!")
            human_delay(2, 4)  # Wait for next dialog
            return True
        except TimeoutException:
            print(f"   ⏭️ Selector not found: {selector}")
            continue
        except Exception as e:
            print(f"   ⚠️ Error with selector: {str(e)}")
            continue
    
    print("❌ Could not find Post button")
    return False


def select_from_computer(driver):
    """Click 'Select from computer' button and handle file input."""
    print("🎯 Looking for 'Select from computer' button...")
    
    wait = WebDriverWait(driver, 15)
    
    # Try to find file input directly first
    file_input_selectors = [
        "//input[@type='file']",
        "//input[@accept*='image']",
        "input[type='file']",
        "input[accept*='image']"
    ]
    
    for selector in file_input_selectors:
        try:
            if selector.startswith("//"):
                file_input = driver.find_element(By.XPATH, selector)
            else:
                file_input = driver.find_element(By.CSS_SELECTOR, selector)
            if file_input:
                print("✅ Found file input directly!")
                return file_input
        except:
            continue
    
    # If no file input found, try clicking "Select from computer" button
    computer_selectors = [
        "//button[contains(text(), 'Select from computer')]",
        "//div[contains(text(), 'Select from computer')]",
        "//span[contains(text(), 'Select from computer')]",
        "//div[@role='button' and contains(text(), 'Select from computer')]"
    ]
    
    for selector in computer_selectors:
        try:
            print(f"🔍 Trying selector: {selector}")
            element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
            human_delay(0.5, 1.5)  # Human-like delay before clicking
            element.click()
            print("✅ Successfully clicked 'Select from computer'!")
            human_delay(1, 2)  # Wait for file dialog
            
            # After clicking, try to find the file input again
            for input_selector in file_input_selectors:
                try:
                    if input_selector.startswith("//"):
                        file_input = driver.find_element(By.XPATH, input_selector)
                    else:
                        file_input = driver.find_element(By.CSS_SELECTOR, input_selector)
                    if file_input:
                        print("✅ Found file input after clicking button!")
                        return file_input
                except:
                    continue
            
            return True
            
        except TimeoutException:
            print(f"   ⏭️ Selector not found: {selector}")
            continue
        except Exception as e:
            print(f"   ⚠️ Error with selector: {str(e)}")
            continue
    
    print("❌ Could not find 'Select from computer' button")
    return False


def upload_image(driver, image_path):
    """Upload an image file using the file input."""
    print(f"📤 Uploading image: {os.path.basename(image_path)}")
    
    try:
        # Ensure the image path is absolute and exists
        if not os.path.isabs(image_path):
            image_path = os.path.abspath(image_path)
        
        if not os.path.exists(image_path):
            print(f"❌ Image file not found: {image_path}")
            return False
        
        # Find the file input element
        file_input_selectors = [
            "//input[@type='file']",
            "//input[@accept*='image']",
            "input[type='file']",
            "input[accept*='image']"
        ]
        
        file_input = None
        for selector in file_input_selectors:
            try:
                if selector.startswith("//"):
                    file_input = driver.find_element(By.XPATH, selector)
                else:
                    file_input = driver.find_element(By.CSS_SELECTOR, selector)
                if file_input:
                    print(f"✅ Found file input with selector: {selector}")
                    break
            except:
                continue
        
        if not file_input:
            print("❌ Could not find file input element")
            return False
        
        # Upload the file
        file_input.send_keys(image_path)
        print("✅ Image uploaded successfully!")
        
        # Wait for upload to process
        print("⏳ Waiting for upload to process...")
        time.sleep(5)
        
        return True
        
    except Exception as e:
        print(f"❌ Error uploading image: {str(e)}")
        return False


def click_next_button(driver):
    """Click the Next button to proceed to the next step."""
    print("🎯 Looking for Next button...")
    
    wait = WebDriverWait(driver, 15)
    
    next_selectors = [
        "//button[contains(text(), 'Next')]",
        "//div[contains(text(), 'Next')]",
        "//span[contains(text(), 'Next')]",
        "//div[@role='button' and contains(text(), 'Next')]"
    ]
    
    for selector in next_selectors:
        try:
            print(f"🔍 Trying selector: {selector}")
            element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
            human_delay(0.5, 1.5)  # Human-like delay before clicking
            element.click()
            print("✅ Successfully clicked Next!")
            human_delay(2, 4)  # Wait for next step to load
            return True
        except TimeoutException:
            print(f"   ⏭️ Selector not found: {selector}")
            continue
        except Exception as e:
            print(f"   ⚠️ Error with selector: {str(e)}")
            continue
    
    print("❌ Could not find Next button")
    return False


def add_caption_and_share(driver, caption=""):
    """Add caption and share the post."""
    print("📝 Adding caption and sharing post...")
    
    try:
        # Try to find caption text area
        if caption:
            caption_selectors = [
                "//textarea[@aria-label='Write a caption...']",
                "//div[@contenteditable='true']",
                "//textarea[contains(@placeholder, 'caption')]"
            ]
            
            caption_element = None
            for selector in caption_selectors:
                try:
                    caption_element = driver.find_element(By.XPATH, selector)
                    if caption_element:
                        break
                except:
                    continue
            
            if caption_element:
                caption_element.clear()
                human_delay(0.5, 1.0)  # Pause before typing
                
                # Type caption character by character with random delays for human-like behavior
                for char in caption:
                    caption_element.send_keys(char)
                    time.sleep(random.uniform(0.03, 0.12))  # Random typing speed
                
                print(f"✅ Added caption: {caption[:50]}...")
                human_delay(1, 2)  # Pause after typing caption
        
        # Click Share button
        share_selectors = [
            "//button[contains(text(), 'Share')]",
            "//div[contains(text(), 'Share')]",
            "//span[contains(text(), 'Share')]",
            "//div[@role='button' and contains(text(), 'Share')]"
        ]
        
        wait = WebDriverWait(driver, 15)
        for selector in share_selectors:
            try:
                print(f"🔍 Looking for Share button: {selector}")
                element = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                human_delay(0.5, 1.5)  # Human-like delay before final click
                element.click()
                print("✅ Successfully shared the post!")
                human_delay(3, 6)  # Wait for post to be processed
                return True
            except TimeoutException:
                continue
            except Exception as e:
                print(f"   ⚠️ Error: {str(e)}")
                continue
        
        print("❌ Could not find Share button")
        return False
        
    except Exception as e:
        print(f"❌ Error sharing post: {str(e)}")
        return False


def create_instagram_post(driver, image_path, caption=""):
    """Complete workflow to create an Instagram post."""
    print(f"\n🚀 Starting Instagram post creation workflow...")
    print(f"📸 Image: {os.path.basename(image_path)}")
    
    try:
        # Step 1: Click Create button
        print("\n📝 Step 1: Clicking Create button...")
        if not click_create_button(driver):
            return False
        
        # Step 2: Click Post button (for image posts)
        print("\n📝 Step 2: Clicking Post button...")
        if not click_post_button(driver):
            return False
        
        # Step 3: Select from computer
        print("\n📝 Step 3: Selecting from computer...")
        file_input = select_from_computer(driver)
        if not file_input:
            return False
        
        # Step 4: Upload the image
        print("\n📝 Step 4: Uploading image...")
        if isinstance(file_input, bool):  # If button was clicked but no input returned
            if not upload_image(driver, image_path):
                return False
        else:  # If file input was returned directly
            try:
                # Make sure the file path is absolute
                if not os.path.isabs(image_path):
                    image_path = os.path.abspath(image_path)
                
                file_input.send_keys(image_path)
                print("✅ Image uploaded via direct input!")
                time.sleep(5)
                
            except Exception as e:
                print(f"❌ Error with direct upload: {str(e)}")
                # Fallback to regular upload method
                if not upload_image(driver, image_path):
                    return False
        
        # Step 5: Click Next (crop/edit)
        print("\n📝 Step 5: Processing crop/edit...")
        if not click_next_button(driver):
            return False
        
        # Step 6: Click Next again (filters)
        print("\n📝 Step 6: Processing filters...")
        if not click_next_button(driver):
            return False
        
        # Step 7: Add caption and share
        print("\n📝 Step 7: Adding caption and sharing...")
        if not add_caption_and_share(driver, caption):
            return False
        
        print("🎉 Post created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error in post creation workflow: {str(e)}")
        return False


def create_text_post(driver, caption):
    """Create a text-only Instagram post."""
    print(f"\n🚀 Starting text post creation workflow...")
    print(f"📝 Caption: {caption[:50]}...")
    
    try:
        # Step 1: Click Create button
        print("\n📝 Step 1: Clicking Create button...")
        if not click_create_button(driver):
            return False
        
        # Step 2: Click Post button for text post
        print("\n📝 Step 2: Clicking Post button...")
        if not click_post_button(driver):
            print("❌ Could not find Post button. Text posts may not be available.")
            return False
        
        # Step 3: Add caption and share
        print("\n📝 Step 3: Adding caption and sharing...")
        if not add_caption_and_share(driver, caption):
            return False
        
        print("🎉 Text post created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error in text post creation workflow: {str(e)}")
        return False


def main():
    """Main function to run the Instagram posting script."""
    print("📸 Instagram Posting Script")
    
    driver = setup_driver()
    
    # Display browser information for debugging
    print("\n" + "="*50)
    get_browser_info(driver)
    print("="*50)
    
    try:
        # Load or prompt for login
        if not load_session(driver):
            # If no valid session, prompt for login
            if not login_to_instagram(driver):
                print("❌ Login failed. Exiting...")
                return
        
        # Check login status
        if not check_login_status(driver):
            print("❌ Not logged in. Exiting...")
            return
        
        print("🎉 Ready to create Instagram posts!")
        
        # Get images from directory (same path as main.py)
        image_directory = os.path.join(os.path.expanduser("~"), "Downloads", "scene_image")
        images = get_images_from_directory(image_directory)
        
        if not images:
            print("\n❌ No images found to upload")
            print(f"📁 Make sure you have images in: {image_directory}")
            print("💡 You can use main.py to download images from Instagram profiles first")
            return
        
        # Show menu for posting options
        while True:
            print("\n" + "="*50)
            print("📤 INSTAGRAM POST OPTIONS")
            print("="*50)
            print("1️⃣  Post a single image (select from list)")
            print("2️⃣  Post multiple images (one by one)")
            print("3️⃣  Post the first image automatically")
            print("4️⃣  Create a text-only post")
            print("5️⃣  Clear saved login session")
            print("6️⃣  Exit")
            
            try:
                choice = input("\nEnter your choice (1-6): ").strip()
                
                if choice == "1":
                    # Show image list and let user select
                    print(f"\n📸 Available images ({len(images)} total):")
                    for i, img in enumerate(images):
                        print(f"   {i+1}. {os.path.basename(img)}")
                    
                    try:
                        img_choice = int(input(f"\nSelect image (1-{len(images)}): ")) - 1
                        if 0 <= img_choice < len(images):
                            selected_image = images[img_choice]
                            caption = input("Enter caption (optional): ").strip()
                            
                            print(f"\n📤 Posting: {os.path.basename(selected_image)}")
                            if create_instagram_post(driver, selected_image, caption):
                                print("✅ Post created successfully!")
                            else:
                                print("❌ Failed to create post")
                        else:
                            print("❌ Invalid selection")
                    except ValueError:
                        print("❌ Please enter a valid number")
                
                elif choice == "2":
                    # Post multiple images
                    num_posts = input(f"How many images to post? (max {len(images)}): ").strip()
                    try:
                        num_posts = int(num_posts)
                        if num_posts > len(images):
                            num_posts = len(images)
                        
                        print(f"\n📤 Posting {num_posts} images...")
                        
                        for i in range(num_posts):
                            image = images[i]
                            print(f"\n--- Posting image {i+1}/{num_posts} ---")
                            caption = input(f"Caption for {os.path.basename(image)} (optional): ").strip()
                            
                            if create_instagram_post(driver, image, caption):
                                print(f"✅ Posted {i+1}/{num_posts}")
                                if i < num_posts - 1:
                                    # Random delay between posts to avoid detection
                                    delay = random.randint(45, 90)  # 45-90 seconds between posts
                                    print(f"⏱️  Waiting {delay} seconds before next post...")
                                    time.sleep(delay)
                            else:
                                print(f"❌ Failed to post {i+1}/{num_posts}")
                                break
                        
                        print("🎉 Batch posting completed!")
                        
                    except ValueError:
                        print("❌ Please enter a valid number")
                
                elif choice == "3":
                    # Post first image automatically
                    first_image = images[0]
                    caption = f"Posted automatically from scene_image folder - {os.path.basename(first_image)}"
                    
                    print(f"\n📤 Auto-posting: {os.path.basename(first_image)}")
                    if create_instagram_post(driver, first_image, caption):
                        print("✅ Auto-post created successfully!")
                    else:
                        print("❌ Failed to create auto-post")
                
                elif choice == "4":
                    # Create text-only post
                    caption = input("\nEnter your text post content: ").strip()
                    if caption:
                        print(f"\n📝 Creating text post...")
                        if create_text_post(driver, caption):
                            print("✅ Text post created successfully!")
                        else:
                            print("❌ Failed to create text post")
                    else:
                        print("❌ Caption cannot be empty for text posts")
                
                elif choice == "5":
                    # Clear saved session
                    print("\n🗑️  Clearing saved login session...")
                    clear_saved_session()
                    print("💡 You'll need to login again next time you run this script")
                
                elif choice == "6":
                    print("\n👋 Exiting...")
                    break
                
                else:
                    print("❌ Invalid choice. Please enter 1, 2, 3, 4, 5, or 6")
                    continue
                
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user. Exiting...")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                continue
    
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")
    
    finally:
        print("\n🔄 Closing browser...")
        driver.quit()
        print("✅ Done!")


if __name__ == "__main__":
    main()
