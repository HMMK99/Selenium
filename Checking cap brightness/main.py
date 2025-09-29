import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from datetime import datetime

import os
import requests
from io import BytesIO
from PIL import Image

def click_on_img(row, col):
    image = driver.find_element(By.XPATH, f"/html/body/div/div/div[2]/div[2]/div/table/tbody/tr[{row}]/td[{col}]")
    image.click()

def process_and_split_image_from_url(image_url, title, grid_rows=3, grid_cols=3):
    """
    Downloads an image, splits it into a grid, and checks the brightness of each tile.

    Args:
        image_url (str): The URL of the input image.
        grid_rows (int): The number of rows to split the image into.
        grid_cols (int): The number of columns to split the image into.
    """
    try:
        # 1. Download the image
        print(f"Downloading image from URL: {image_url}...")
        response = requests.get(image_url)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)

        # Open the image directly from memory using BytesIO
        img = Image.open(BytesIO(response.content))
        
        # Get image name from URL
        img_name = os.path.basename(image_url).split('.')[0]
        
        width, height = img.size
        print(f"Image downloaded. Dimensions: {width}x{height} pixels.")

        # 2. Divide the image into a grid
        tile_width = width // grid_cols
        tile_height = height // grid_rows
        
        output_dir = f"E:\\New_folder"
        os.makedirs(output_dir, exist_ok=True)
        print(f"\nSplitting image into a {grid_rows}x{grid_cols} grid and saving tiles to '{output_dir}'.")
        n = 0
        for row in range(grid_rows):
            for col in range(grid_cols):
                left = col * tile_width
                upper = row * tile_height
                right = left + tile_width
                lower = upper + tile_height

                # Adjust the last tiles to include any remainder pixels
                if col == grid_cols - 1:
                    right = width
                if row == grid_rows - 1:
                    lower = height

                box = (left, upper, right, lower)
                tile = img.crop(box)

                # 3. Check the brightness of the current tile
                # brightness = get_image_brightness(tile)
                
                tile_filename = f"TestImg{n+100}.jpg"
                tile_path = os.path.join(output_dir, tile_filename)
                tile.save(tile_path)

                url = "http://127.0.0.1:8000/classify"
                files = {"image": open(tile_path, "rb")}
                data = {"description": title}

                response = requests.post(url, files=files, data=data).json()
                print(response)

                if response['result']:
                    click_on_img(row + 1, col + 1)
                n += 1
                print(f"  - Tile {row+1}-{col+1} saved as '{tile_filename}' | Brightness: {response['avg_brightness']:.2f}")

    except requests.exceptions.RequestException as e:
        print(f"Error downloading the image: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

driver = webdriver.Chrome()
driver.get("https://www.google.com/recaptcha/api2/demo?authuser=2")

captcha_iframe = driver.find_element(By.XPATH, "/html/body/div[1]/form/fieldset/ul/li[5]/div/div[1]/div/div/iframe")
captcha_iframe.click()

time.sleep(5)

iframe_element = driver.find_element(By.XPATH, "/html/body/div[2]/div[4]/iframe")
driver.switch_to.frame(iframe_element)

title = driver.find_element(By.XPATH, "/html/body/div/div/div[2]/div[1]/div[1]/div/strong").text

capImg = driver.find_element(By.XPATH, "/html/body/div/div/div[2]/div[2]/div/table/tbody/tr[1]/td[1]/div/div[1]/img").get_attribute("src")

verify = driver.find_element(By.XPATH, "/html/body/div/div/div[3]/div[2]/div[1]/div[2]/button")

print(title)

process_and_split_image_from_url(capImg, title)

verify.click()


time.sleep(100)

driver.quit()