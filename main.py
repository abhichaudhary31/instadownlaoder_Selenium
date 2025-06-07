import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


def download_images(profile_url, num_images=10, download_dir="downloads"):
    """Downloads images from a public Instagram profile.

    Args:
        profile_url: The URL of the Instagram profile.
        num_images: The number of images to download (default: 10).
        download_dir: The directory to save the downloaded images (default: "downloads").
    """

    # Set up Chrome options for headless browsing (optional, but recommended)
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run Chrome in headless mode
    chrome_options.add_argument("--disable-gpu")  # Disable GPU acceleration
    # You may need to adjust the path to your chromedriver
    # If it's in your PATH, you can omit the service argument
    service = ChromeService(executable_path="/Users/abhchaudhary/Downloads/chromedriver-mac-arm64/chromedriver")  
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get(profile_url)
        time.sleep(5)  # Adjust as needed for page load

        # Find image elements.  Instagram's HTML structure can change, so this may need updates.
        # This selector looks for img tags within a div that likely contains a post.
        image_elements = driver.find_elements(By.CSS_SELECTOR, "div[class='_aagv'] img")

        if not image_elements:
            print("Could not find image elements.  Instagram's HTML might have changed. Check selectors")
            return

        os.makedirs(download_dir, exist_ok=True)

        downloaded_count = 0
        for img_element in image_elements:
            if downloaded_count >= num_images:
                break
            try:
                img_url = img_element.get_attribute("src")
                if img_url:
                    img_data = requests.get(img_url).content
                    with open(os.path.join(download_dir, f"image_{downloaded_count + 1}.jpg"), "wb") as f:
                        f.write(img_data)
                    downloaded_count += 1
                    print(f"Downloaded image {downloaded_count}/{num_images}")
            except Exception as e:
                print(f"Error downloading image: {e}")
        print(f"Downloaded {downloaded_count} images to {download_dir}")

    finally:
        driver.quit()


if __name__ == "__main__":
    profile_url = input("Enter the Instagram profile URL: ")
    num_images_to_download = int(input("Enter the number of images to download (default 10): ") or 10)
    download_images(profile_url, num_images_to_download)
