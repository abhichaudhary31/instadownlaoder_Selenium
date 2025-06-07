import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager


def setup_driver():
    """Set up and return a configured Chrome WebDriver."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)


def download_images(profile_url, num_images=10, download_dir="downloads"):
    """Downloads images from a public Instagram profile.

    Args:
        profile_url: The URL of the Instagram profile.
        num_images: The number of images to download (default: 10).
        download_dir: The directory to save the downloaded images (default: "downloads").
    """
    
    if not profile_url.startswith("https://www.instagram.com/"):
        profile_url = f"https://www.instagram.com/{profile_url.strip('/')}/"
    
    driver = setup_driver()
    print(f"Accessing profile: {profile_url}")
    
    try:
        driver.get(profile_url)
        
        # Wait for the images to load
        wait = WebDriverWait(driver, 10)
        try:
            # First, wait for any posts to be visible
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "article")))
        except TimeoutException:
            print("Error: Could not load the Instagram profile. Make sure it's public and exists.")
            return

        # Scroll to load more images if needed
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height or len(driver.find_elements(By.TAG_NAME, "img")) >= num_images:
                break
            last_height = new_height

        # Find all image elements
        image_elements = driver.find_elements(By.CSS_SELECTOR, "img[srcset]")
        
        if not image_elements:
            print("Could not find any images. The profile might be private or Instagram's HTML structure might have changed.")
            return

        # Create download directory
        os.makedirs(download_dir, exist_ok=True)
        print(f"Saving images to: {os.path.abspath(download_dir)}")

        # Download images
        downloaded_count = 0
        seen_urls = set()
        
        for img_element in image_elements:
            if downloaded_count >= num_images:
                break
                
            try:
                # Get the highest quality image URL from srcset
                srcset = img_element.get_attribute("srcset")
                if not srcset:
                    continue
                    
                # Get the last URL from srcset (usually highest quality)
                img_url = srcset.split(",")[-1].split()[0]
                
                if img_url in seen_urls:
                    continue
                    
                seen_urls.add(img_url)
                
                # Download the image
                response = requests.get(img_url, timeout=10)
                response.raise_for_status()
                
                # Save the image
                file_extension = "jpg"  # Default extension
                content_type = response.headers.get('content-type', '')
                if 'png' in content_type:
                    file_extension = 'png'
                elif 'jpeg' in content_type or 'jpg' in content_type:
                    file_extension = 'jpg'
                    
                filename = os.path.join(download_dir, f"instagram_image_{downloaded_count + 1}.{file_extension}")
                
                with open(filename, "wb") as f:
                    f.write(response.content)
                
                downloaded_count += 1
                print(f"Downloaded image {downloaded_count}/{num_images}")
                
            except Exception as e:
                print(f"Error downloading image: {str(e)}")
                continue

        print(f"\nSuccessfully downloaded {downloaded_count} images to {os.path.abspath(download_dir)}")

    except Exception as e:
        print(f"An error occurred: {str(e)}")
    
    finally:
        driver.quit()


def main():
    print("Instagram Image Downloader")
    print("-" * 30)
    
    while True:
        profile_url = input("\nEnter Instagram profile URL or username (or 'quit' to exit): ").strip()
        
        if profile_url.lower() == 'quit':
            break
            
        try:
            num_images = input("Enter the number of images to download (default 10): ").strip()
            num_images = int(num_images) if num_images else 10
            
            if num_images <= 0:
                print("Please enter a positive number of images.")
                continue
                
            download_images(profile_url, num_images)
            
        except ValueError:
            print("Please enter a valid number for the image count.")
        except Exception as e:
            print(f"An error occurred: {str(e)}")
        
        print("\nDone! You can start another download or type 'quit' to exit.")


if __name__ == "__main__":
    main()
