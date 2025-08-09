import time
import os
import glob
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


def setup_driver():
    """Set up and return a configured Chrome WebDriver."""
    chrome_options = Options()
    
    # Basic Chrome options
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1366,768")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Use system ChromeDriver
    driver = webdriver.Chrome(options=chrome_options)
    
    return driver


def check_login_status(driver):
    """Check if user is already logged into Instagram."""
    print("🔍 Checking Instagram login status...")
    
    try:
        # Go to Instagram home page
        driver.get("https://www.instagram.com/")
        time.sleep(3)
        
        # Check if already logged in by looking for profile elements
        profile_indicators = [
            "//a[contains(@href, '/accounts/')]",
            "//svg[@aria-label='Profile']", 
            "//span[contains(text(), 'Profile')]",
            "[data-testid='user-avatar']",
            "//a[contains(@href, 'direct')]"  # Direct messages link
        ]
        
        for indicator in profile_indicators:
            try:
                if indicator.startswith("//"):
                    element = driver.find_element(By.XPATH, indicator)
                else:
                    element = driver.find_element(By.CSS_SELECTOR, indicator)
                if element:
                    print("✅ Already logged in!")
                    return True
            except:
                continue
                
        print("❌ Not logged in. Please login first using main.py")
        return False
        
    except Exception as e:
        print(f"❌ Error checking login status: {str(e)}")
        return False


def get_images_from_directory(directory_path):
    """Get all image files from the specified directory."""
    print(f"📁 Looking for images in: {directory_path}")
    
    if not os.path.exists(directory_path):
        print(f"❌ Directory not found: {directory_path}")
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
            element.click()
            print("✅ Successfully clicked Create button!")
            time.sleep(3)
            return True
        except TimeoutException:
            print(f"   ⏭️ Selector not found: {selector}")
            continue
        except Exception as e:
            print(f"   ⚠️ Error with selector: {str(e)}")
            continue
    
    print("❌ Could not find Create button")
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
            element.click()
            print("✅ Successfully clicked 'Select from computer'!")
            time.sleep(2)
            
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
            element.click()
            print("✅ Successfully clicked Next!")
            time.sleep(3)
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
                caption_element.send_keys(caption)
                print(f"✅ Added caption: {caption[:50]}...")
                time.sleep(2)
        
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
                element.click()
                print("✅ Successfully shared the post!")
                time.sleep(5)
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
        
        # Step 2: Click Select from computer
        print("\n📝 Step 2: Selecting from computer...")
        file_input = select_from_computer(driver)
        if not file_input:
            return False
        
        # Step 3: Upload the image
        print("\n📝 Step 3: Uploading image...")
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
        
        # Step 4: Click Next (crop/edit)
        print("\n📝 Step 4: Processing crop/edit...")
        if not click_next_button(driver):
            return False
        
        # Step 5: Click Next again (filters)
        print("\n📝 Step 5: Processing filters...")
        if not click_next_button(driver):
            return False
        
        # Step 6: Add caption and share
        print("\n📝 Step 6: Adding caption and sharing...")
        if not add_caption_and_share(driver, caption):
            return False
        
        print("🎉 Post created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error in post creation workflow: {str(e)}")
        return False


def main():
    print("Instagram Post Creator")
    print("=" * 40)
    
    # Setup driver
    print("\n🔧 Setting up browser...")
    driver = setup_driver()
    
    try:
        # Check if logged in
        if not check_login_status(driver):
            print("❌ Please login first using main.py script")
            return
        
        # Get images from directory
        image_directory = "/Users/abhchaudhary/Downloads/scene_image"
        images = get_images_from_directory(image_directory)
        
        if not images:
            print("❌ No images found to upload")
            return
        
        # Show menu for posting options
        while True:
            print("\n" + "="*50)
            print("📤 INSTAGRAM POST OPTIONS")
            print("="*50)
            print("1️⃣  Post a single image (select from list)")
            print("2️⃣  Post multiple images (one by one)")
            print("3️⃣  Post the first image automatically")
            print("4️⃣  Exit")
            
            try:
                choice = input("\nEnter your choice (1-4): ").strip()
                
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
                                    print("⏱️  Waiting 30 seconds before next post...")
                                    time.sleep(30)  # Wait between posts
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
                    print("\n👋 Exiting...")
                    break
                
                else:
                    print("❌ Invalid choice. Please enter 1, 2, 3, or 4")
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
