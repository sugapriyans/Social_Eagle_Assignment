import  pyautogui
import time

'''
# Get the current mouse position
current_mouse_position = pyautogui.position()
print(current_mouse_position)
pyautogui.moveTo(100, 100, duration=1) 
time.sleep(1)  # Wait for 1 second
pyautogui.rightClick()
'''
#screenshot
screenshot = pyautogui.screenshot()
screenshot.save('screenshot.png')  # Save the screenshot to a file