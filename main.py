import time
import getpass
import os
import requests
import urllib.parse
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


def setup_driver():
    """Set up and return a configured Chrome WebDriver."""
    chrome_options = Options()
    # Remove headless mode so you can see the browser
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Use system ChromeDriver (same approach as test_selenium.py)
    return webdriver.Chrome(options=chrome_options)


def login_to_instagram(driver, username, password):
    """Login to Instagram with provided credentials."""
    print("Navigating to Instagram login page...")
    
    try:
        # Navigate to Instagram login page
        driver.get("https://www.instagram.com/accounts/login/?hl=en")
        
        # Wait for login form to load
        wait = WebDriverWait(driver, 15)
        
        # Accept cookies if present
        try:
            accept_cookies = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Accept All') or contains(text(), 'Allow')]")))
            accept_cookies.click()
            time.sleep(2)
            print("Accepted cookies.")
        except TimeoutException:
            print("No cookie banner found or already accepted.")
        
        # Find and fill username field
        print("Entering username...")
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
        username_field.clear()
        username_field.send_keys(username)
        
        # Find and fill password field
        print("Entering password...")
        password_field = driver.find_element(By.NAME, "password")
        password_field.clear()
        password_field.send_keys(password)
        
        # Click login button
        print("Clicking login button...")
        login_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        login_button.click()
        
        # Wait for login to complete
        time.sleep(5)
        
        # Handle "Save Login Info" popup
        try:
            not_now_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
            )
            not_now_button.click()
            time.sleep(2)
            print("Dismissed 'Save Login Info' popup.")
        except TimeoutException:
            print("No 'Save Login Info' popup found.")
        
        # Handle notifications popup
        try:
            not_now_notifications = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
            )
            not_now_notifications.click()
            time.sleep(2)
            print("Dismissed notifications popup.")
        except TimeoutException:
            print("No notifications popup found.")
        
        # Check if login was successful by looking for multiple indicators
        time.sleep(5)  # Wait a bit longer for page to load
        
        success_indicators = [
            "instagram.com" in driver.current_url and "login" not in driver.current_url,
            "challenge" in driver.current_url,  # Sometimes Instagram shows challenge page
            len(driver.find_elements(By.XPATH, "//a[contains(@href, '/accounts/')]")) > 0,
            len(driver.find_elements(By.XPATH, "//span[contains(text(), 'Profile')]")) > 0
        ]
        
        if any(success_indicators):
            current_url = driver.current_url
            print(f"✅ Login successful! Current URL: {current_url}")
            
            # Handle any additional popups or challenges
            time.sleep(3)
            
            # If we're on a challenge page, wait a bit for user to handle it
            if "challenge" in current_url:
                print("⚠️ Instagram challenge detected. Please complete it manually...")
                input("Press Enter after completing the challenge...")
            
            return True
        else:
            print(f"❌ Login may have failed. Current URL: {driver.current_url}")
            print("💡 Please check the browser window and complete login manually if needed.")
            
            # Give user a chance to complete login manually
            manual_completion = input("Did you complete login manually? (y/n): ").strip().lower()
            if manual_completion == 'y':
                return True
            else:
                return False
        
    except Exception as e:
        print(f"❌ Login failed: {str(e)}")
        return False


def navigate_to_profile(driver, profile_url):
    """Navigate to the specified Instagram profile."""
    print(f"Navigating to profile: {profile_url}")
    
    try:
        driver.get(profile_url)
        
        # Wait for profile to load
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
        
        print("✅ Successfully navigated to The Hindu profile!")
        print("You can now see the profile page.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error navigating to profile: {str(e)}")
        return False


def setup_download_directory():
    """Set up the download directory for saving images."""
    # Create downloads/scene_image directory (matches post.py expectation)
    downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    scene_image_dir = os.path.join(downloads_dir, "scene_image")
    
    if not os.path.exists(scene_image_dir):
        os.makedirs(scene_image_dir, exist_ok=True)
        print(f"📁 Created directory: {scene_image_dir}")
    else:
        print(f"📁 Using existing directory: {scene_image_dir}")
    
    return scene_image_dir


def download_image(image_url, save_path, driver=None, timeout=30):
    """Download an image from the given URL and save it to the specified path."""
    try:
        # Set up headers to mimic a browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Referer': 'https://www.instagram.com/',
        }
        
        # Create a session and try to use cookies from selenium driver
        session = requests.Session()
        session.headers.update(headers)
        
        if driver:
            try:
                # Get cookies from selenium and add them to the session
                selenium_cookies = driver.get_cookies()
                for cookie in selenium_cookies:
                    session.cookies.set(cookie['name'], cookie['value'], domain=cookie.get('domain', '.instagram.com'))
            except Exception as e:
                print(f"⚠️ Warning: Could not get cookies from driver: {str(e)}")
        
        # Send a GET request to the image URL
        response = session.get(image_url, stream=True, timeout=timeout)
        response.raise_for_status()  # Raise an error for bad responses
        
        # Check content type to ensure it's an image
        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            print(f"⚠️ Warning: Content type is {content_type}, expected image/*")
        
        # Get the total size of the file
        total_size = int(response.headers.get('content-length', 0))
        
        print(f"📥 Downloading: {os.path.basename(save_path)}")
        if total_size > 0:
            print(f"   Size: {total_size / (1024 * 1024):.1f} MB")
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Download the file in chunks
        downloaded = 0
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)
                    downloaded += len(chunk)
                    
                    # Show progress for larger files
                    if total_size > 0 and total_size > 1024 * 1024:  # Show progress for files > 1MB
                        progress = (downloaded / total_size) * 100
                        print(f"\r   Progress: {progress:.1f}%", end='', flush=True)
        
        if total_size > 1024 * 1024:
            print()  # New line after progress
        
        # Verify the file was downloaded and has content
        if os.path.exists(save_path) and os.path.getsize(save_path) > 0:
            print(f"✅ Image saved: {save_path} ({os.path.getsize(save_path)} bytes)")
            return True
        else:
            print(f"❌ Download failed: File is empty or doesn't exist")
            return False
        
    except Exception as e:
        print(f"❌ Error downloading image: {str(e)}")
        return False


def get_image_extension_from_url(url):
    """Extract file extension from image URL."""
    try:
        # Parse the URL and get the path
        parsed_url = urllib.parse.urlparse(url)
        path = parsed_url.path
        
        # Get extension from path
        _, ext = os.path.splitext(path)
        
        # Default to .jpg if no extension found
        if not ext or ext not in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            ext = '.jpg'
        
        return ext
    except:
        return '.jpg'


def download_profile_picture(driver, username, save_dir):
    """Download the profile picture of the given Instagram user."""
    try:
        # Navigate to the user's profile page
        profile_url = f"https://www.instagram.com/{username}/"
        print(f"🔍 Getting profile picture for: {username}")
        driver.get(profile_url)
        
        # Wait for the profile picture to load
        wait = WebDriverWait(driver, 15)
        
        # Try multiple selectors for profile picture
        profile_picture_selectors = [
            "img[alt*='profile picture']",
            "img[alt*='Profile picture']",
            "//img[contains(@alt, 'profile picture') or contains(@alt, 'Profile picture')]",
            "header img",
            "//header//img"
        ]
        
        profile_picture = None
        for selector in profile_picture_selectors:
            try:
                if selector.startswith("//"):
                    profile_picture = wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                else:
                    profile_picture = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                break
            except TimeoutException:
                continue
        
        if not profile_picture:
            print("❌ Could not find profile picture")
            return False
        
        # Get the URL of the profile picture
        image_url = profile_picture.get_attribute("src")
        if not image_url:
            print("❌ Could not get profile picture URL")
            return False
        
        print(f"🔗 Profile picture URL found: {image_url[:100]}...")
        
        # Get file extension from URL
        ext = get_image_extension_from_url(image_url)
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{username}_profile_picture_{timestamp}{ext}"
        save_path = os.path.join(save_dir, filename)
        
        # Download the image
        return download_image(image_url, save_path, driver)
        
    except Exception as e:
        print(f"❌ Error downloading profile picture: {str(e)}")
        return False


def download_post_images(driver, post_url, save_dir, max_images=5):
    """Download images from a specific Instagram post."""
    try:
        print(f"🔍 Getting images from post: {post_url}")
        
        # Navigate to post with retry logic
        for attempt in range(3):
            try:
                driver.get(post_url)
                break
            except Exception as e:
                print(f"⚠️ Attempt {attempt + 1} failed: {str(e)}")
                if attempt < 2:
                    time.sleep(5)
                    continue
                else:
                    raise e
        
        # Wait for post to load
        wait = WebDriverWait(driver, 20)
        
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "article")))
        except:
            # Fallback - wait for any main content
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
        
        # Wait extra time for images to load
        time.sleep(5)
        
        # Scroll to ensure images are loaded
        driver.execute_script("window.scrollTo(0, 500);")
        time.sleep(3)
        
        # Find all images with improved approach
        images = []
        
        try:
            # Strategy 1: Look for images in article elements (main post content)
            print("   🔍 Looking for images in article elements...")
            article_images = driver.find_elements(By.CSS_SELECTOR, "article img")
            print(f"   Found {len(article_images)} images in articles")
            
            # Strategy 2: Look for images with Instagram CDN URLs
            print("   🔍 Looking for all images...")
            all_images = driver.find_elements(By.TAG_NAME, "img")
            print(f"   Found {len(all_images)} total img elements")
            
            # Combine and filter images
            candidate_images = article_images + all_images
            
            for img in candidate_images:
                try:
                    img_url = img.get_attribute("src")
                    if not img_url:
                        continue
                    
                    # Check if it's an Instagram CDN image
                    if not any(domain in img_url for domain in ["instagram.com", "cdninstagram.com", "fbcdn.net"]):
                        continue
                    
                    # Skip profile pictures and icons
                    alt_text = img.get_attribute("alt") or ""
                    if any(keyword in alt_text.lower() for keyword in ["profile picture", "avatar", "story", "verified"]):
                        continue
                    
                    # Get image dimensions to filter out small images/icons
                    try:
                        # Try to get actual rendered size
                        width = img.size.get("width", 0) if img.size else 0
                        height = img.size.get("height", 0) if img.size else 0
                        
                        # Also check CSS width/height attributes
                        style_width = img.get_attribute("width")
                        style_height = img.get_attribute("height")
                        
                        if style_width and style_width.isdigit():
                            width = max(width, int(style_width))
                        if style_height and style_height.isdigit():
                            height = max(height, int(style_height))
                        
                        # Filter by size (must be reasonably large for a post image)
                        if width > 150 and height > 150:
                            if img_url not in images:
                                images.append(img_url)
                                print(f"   ✅ Found image: {width}x{height} - {img_url[:80]}...")
                        else:
                            print(f"   ⏭️ Skipping small image: {width}x{height}")
                            
                    except Exception as size_error:
                        # If we can't get size, check URL patterns for high-quality images
                        if any(pattern in img_url for pattern in ["1080x1080", "c0.0", "s1080x1080", "e35"]):
                            if img_url not in images:
                                images.append(img_url)
                                print(f"   ✅ Found image by URL pattern: {img_url[:80]}...")
                        else:
                            print(f"   ⏭️ Skipping image (size check failed, no quality pattern): {img_url[:80]}...")
                            
                except Exception as e:
                    print(f"   ⚠️ Error processing image element: {str(e)}")
                    continue
                    
        except Exception as e:
            print(f"❌ Error finding images: {str(e)}")
            return False
        
        if not images:
            print("❌ No suitable images found in the post")
            return False
        
        # Remove duplicates
        images = list(set(images))
        print(f"📸 Found {len(images)} unique images to download")
        
        # Download images (limit to max_images)
        downloaded_count = 0
        for i, img_url in enumerate(images[:max_images]):
            try:
                print(f"🔗 Image {i+1} URL: {img_url[:100]}...")
                
                # Get file extension
                ext = get_image_extension_from_url(img_url)
                
                # Create filename with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"instagram_post_image_{timestamp}_{i+1}{ext}"
                save_path = os.path.join(save_dir, filename)
                
                # Download the image
                if download_image(img_url, save_path, driver):
                    downloaded_count += 1
                    print(f"✅ Downloaded image {i+1}/{len(images)}")
                else:
                    print(f"❌ Failed to download image {i+1}")
                
                # Small delay between downloads
                time.sleep(2)
                
            except Exception as e:
                print(f"⚠️  Error processing image {i+1}: {str(e)}")
                continue
        
        print(f"✅ Downloaded {downloaded_count} images from the post")
        return downloaded_count > 0
        
    except Exception as e:
        print(f"❌ Error downloading post images: {str(e)}")
        return False


def download_recent_posts_images(driver, username, save_dir, num_posts=3, max_images_per_post=2):
    """Download images from recent posts of a user."""
    try:
        # Navigate to the user's profile page
        profile_url = f"https://www.instagram.com/{username}/"
        print(f"🔍 Getting recent posts from: {username}")
        driver.get(profile_url)
        
        # Wait for profile to load
        wait = WebDriverWait(driver, 15)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "main")))
        
        # Scroll down a bit to load more content
        driver.execute_script("window.scrollTo(0, 800);")
        time.sleep(5)  # Give more time for content to load
        
        # Find post links with multiple selectors
        post_links = []
        
        # Try different selectors for post links
        post_selectors = [
            "a[href*='/p/']",
            "article a[href*='/p/']",
            "//a[contains(@href, '/p/')]",
            "div[style*='padding-bottom'] a[href*='/p/']"
        ]
        
        for selector in post_selectors:
            try:
                print(f"🔍 Trying selector: {selector}")
                
                if selector.startswith("//"):
                    post_elements = driver.find_elements(By.XPATH, selector)
                else:
                    post_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                
                print(f"   Found {len(post_elements)} potential post elements")
                
                for element in post_elements[:num_posts]:
                    href = element.get_attribute("href")
                    if href and "/p/" in href and href not in post_links:
                        post_links.append(href)
                        print(f"   ✅ Added post: {href}")
                
                if post_links:
                    break  # Found posts, no need to try other selectors
                    
            except Exception as e:
                print(f"   ❌ Selector failed: {str(e)}")
                continue
        
        print(f"📄 Found {len(post_links)} recent posts")
        
        if not post_links:
            # Try to scroll and look again
            print("🔄 No posts found, trying to scroll and search again...")
            driver.execute_script("window.scrollTo(0, 1200);")
            time.sleep(3)
            
            # Try a more general approach
            try:
                # Look for any links containing '/p/'
                all_links = driver.find_elements(By.TAG_NAME, "a")
                for link in all_links:
                    href = link.get_attribute("href")
                    if href and "/p/" in href and len(post_links) < num_posts:
                        if href not in post_links:
                            post_links.append(href)
                            print(f"   🔗 Found post link: {href}")
                
            except Exception as e:
                print(f"❌ Fallback search failed: {str(e)}")
        
        if not post_links:
            print("❌ Still no posts found. The profile might be private or have no posts.")
            return False
        
        # Download images from each post
        total_downloaded = 0
        for i, post_url in enumerate(post_links):
            print(f"\n📸 Processing post {i+1}/{len(post_links)}: {post_url}")
            if download_post_images(driver, post_url, save_dir, max_images_per_post):
                total_downloaded += 1
            
            # Small delay between posts
            time.sleep(3)
        
        print(f"\n✅ Processed {total_downloaded} posts successfully")
        return total_downloaded > 0
        
    except Exception as e:
        print(f"❌ Error downloading recent posts: {str(e)}")
        return False


def main():
    print("Instagram Login and Image Downloader")
    print("=" * 40)
    
    # IMPORTANT: Replace with your actual Instagram credentials
    username = "kaashkabhi"
    password = "GAme@@12"
    
    if not username or not password or username == "your_username_here" or password == "your_password_here":
        print("❌ Please update the username and password in the script!")
        print("Edit lines with your actual Instagram credentials.")
        return
    
    # Setup download directory
    print("\nSetting up download directory...")
    save_dir = setup_download_directory()
    
    # Setup driver
    print("\nSetting up browser...")
    driver = setup_driver()
    
    try:
        # Login to Instagram
        if login_to_instagram(driver, username, password):
            print("\n" + "="*40)
            print("🎉 Login successful!")
            
            # Navigate to The Hindu profile
            target_username = "the_hindu"
            if navigate_to_profile(driver, f"https://www.instagram.com/{target_username}/?hl=en"):
                print(f"\n✅ Successfully navigated to @{target_username} profile!")
                
                # Show download options menu
                while True:
                    print("\n" + "="*50)
                    print("📥 IMAGE DOWNLOAD OPTIONS")
                    print("="*50)
                    print("1️⃣  Download profile picture only")
                    print("2️⃣  Download images from recent posts (3 posts, 2 images each)")
                    print("3️⃣  Download profile picture + recent post images")
                    print("4️⃣  Download from a specific post URL")
                    print("5️⃣  Exit and close browser")
                    
                    try:
                        choice = input("\nEnter your choice (1-5): ").strip()
                        
                        if choice == "1":
                            print(f"\n📸 Downloading profile picture for @{target_username}...")
                            download_profile_picture(driver, target_username, save_dir)
                        
                        elif choice == "2":
                            print(f"\n📸 Downloading images from recent posts of @{target_username}...")
                            download_recent_posts_images(driver, target_username, save_dir, num_posts=3, max_images_per_post=2)
                        
                        elif choice == "3":
                            print(f"\n📸 Downloading profile picture and recent posts for @{target_username}...")
                            download_profile_picture(driver, target_username, save_dir)
                            time.sleep(2)
                            download_recent_posts_images(driver, target_username, save_dir, num_posts=3, max_images_per_post=2)
                        
                        elif choice == "4":
                            post_url = input("\nEnter the Instagram post URL: ").strip()
                            if post_url and "instagram.com" in post_url and "/p/" in post_url:
                                print(f"\n📸 Downloading images from specific post...")
                                download_post_images(driver, post_url, save_dir, max_images=5)
                            else:
                                print("❌ Invalid Instagram post URL. Please enter a valid URL containing '/p/'")
                        
                        elif choice == "5":
                            print("\n👋 Exiting...")
                            break
                        
                        else:
                            print("❌ Invalid choice. Please enter 1, 2, 3, 4, or 5")
                            continue
                        
                        # Show download location after successful download
                        print(f"\n📁 Images saved to: {save_dir}")
                        
                    except KeyboardInterrupt:
                        print("\n\n👋 Interrupted by user. Exiting...")
                        break
                    except Exception as e:
                        print(f"❌ Error: {str(e)}")
                        continue
            else:
                print("❌ Failed to navigate to profile.")
        else:
            print("❌ Login failed. Please check your credentials.")
    
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")
    
    finally:
        print("\n🔄 Closing browser...")
        driver.quit()
        print("✅ Done!")


if __name__ == "__main__":
    main()
