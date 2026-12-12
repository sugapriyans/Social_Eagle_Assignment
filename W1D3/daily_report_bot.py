
import pyautogui
import pyperclip
import time
import re
import os
from datetime import datetime

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1


def open_chrome():

    # Open Windows Run dialog
    pyautogui.hotkey('win', 'r')
    time.sleep(2)

    # Launch Chrome
    pyautogui.write('chrome', interval=0.1)
    pyautogui.press('enter')
    time.sleep(5)

    # Navigate to AccuWeather
    pyautogui.hotkey('ctrl', 'l')

    url = 'https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671'

    pyperclip.copy(url)
    pyautogui.hotkey('ctrl', 'v')
    pyautogui.press('enter')

    # Wait for website to load
    time.sleep(10)

    print("AccuWeather Chennai opened successfully")





def fetch_weather_data():

    # Select all webpage content
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(1)

    # Copy selected content
    pyautogui.hotkey('ctrl', 'c')
    time.sleep(2)

    # Read clipboard content into Python
    page_text = pyperclip.paste()

    #print("\n--- Copied AccuWeather Page Content ---")
    #print(page_text[:2000])

    return page_text



def extract_weather_data(page_text):

    # Split webpage content into individual lines
    lines = [line.strip() for line in page_text.splitlines() if line.strip()]

    # Find temperature values
    temperature = None

    for line in lines:
        match = re.search(r'\b\d{1,2}\s*°\s*[CF]?\b', line)

        if match:
            temperature = match.group()
            break

    # Find weather condition
    weather_conditions = [
        "Cloudy",
        "Mostly Cloudy",
        "Partly Cloudy",
        "Sunny",
        "Mostly Sunny",
        "Clear",
        "Rain",
        "Showers",
        "Thunderstorms"
    ]

    condition = None

    for line in lines:
        for weather in weather_conditions:
            if weather.lower() == line.lower():
                condition = weather
                break

        if condition:
            break

    print("\n--- Extracted Weather Information ---")
    print("Temperature:", temperature)
    print("Weather Condition:", condition)

    return temperature, condition




def open_excel_and_enter_data(temperature, condition):

    # Generate current date and time
    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Prepare weather information
    weather_data = f"Chennai - {temperature}, {condition}"

    # Prepare comment
    comment = "Mostly cloudy today"

    # Prepare Excel data
    excel_data = (
        "Date & Time\tWeather Data\tComment\n"
        f"{current_datetime}\t{weather_data}\t{comment}"
    )

    # Open Excel
    pyautogui.hotkey('win', 'r')
    time.sleep(2)

    pyautogui.write('excel', interval=0.1)
    pyautogui.press('enter')
    time.sleep(8)

    # Open a new blank workbook
    pyautogui.hotkey('ctrl', 'n')
    time.sleep(4)

    # Click Blank workbook
    pyautogui.click(x=324, y=218)

    # Wait for worksheet to load
    time.sleep(5)

    # Copy report data
    pyperclip.copy(excel_data)

    # Paste into worksheet
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(3)

    print("Weather report pasted into Excel worksheet")



def save_excel_file():

    # Generate today's date
    today = datetime.now().strftime("%Y-%m-%d")

    # Create filename
    filename = f"daily_report_{today}.xlsx"

    # Get current project directory
    file_path = os.path.join(os.getcwd(), filename)

    # Open Excel Save As dialog
    pyautogui.press('f12')
    time.sleep(3)

    # Enter the complete file path
    pyperclip.copy(file_path)
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.hotkey('ctrl', 'v')

    # Save the workbook
    pyautogui.press('enter')
    time.sleep(5)

    # Verify that the file exists
    if os.path.exists(file_path):
        print("Excel file saved successfully!")
        print("File location:", file_path)
    else:
        print("Excel file not found. Please check Save As dialog.")



def capture_excel_screenshot():

    # Bring Excel window to foreground
    #pyautogui.hotkey('alt', 'tab')
    #time.sleep(2)

    # Capture screenshot
    today = datetime.now().strftime("%Y-%m-%d")

    screenshot_name = f"daily_report_{today}.png"

    screenshot_path = os.path.join(
        os.getcwd(),
        screenshot_name
    )

    pyautogui.screenshot().save(screenshot_path)

    # Verify screenshot
    if os.path.exists(screenshot_path):
        print("Screenshot saved successfully!")
        print("Screenshot location:", screenshot_path)
    else:
        print("Screenshot capture failed!")




# Execute
# Step 1: Open Chrome
open_chrome()

# Step 2: Fetch webpage content
weather_text = fetch_weather_data()

# Step 3: Extract weather information
temperature, condition = extract_weather_data(weather_text)

# Step 4: Open Excel and enter report
open_excel_and_enter_data(temperature, condition)

# Step 5: Save Excel file
save_excel_file()

# Step 6: Capture screenshot
capture_excel_screenshot()