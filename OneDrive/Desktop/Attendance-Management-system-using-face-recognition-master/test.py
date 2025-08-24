import requests
import cv2
import numpy as np

url = "http://192.168.0.6:8080/shot.jpg"

while True:
    try:
        # Get frame from IP camera
        response = requests.get(url, timeout=1)
        image_array = np.array(bytearray(response.content), dtype=np.uint8)
        img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        if img is None:
            print("Failed to decode the image from the camera stream.")
            continue

        cv2.imshow("IP Camera", img)

    except Exception as e:
        print(f"Error accessing camera stream: {e}")

    # Exit on pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
