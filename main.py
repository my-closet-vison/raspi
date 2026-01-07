import time
import requests
import serial
import RPi.GPIO as GPIO
from picamera2 import Picamera2
from libcamera import Transform
 
#GPIO設定 
GREEN_LED = 27
RED_LED = 22
 
GPIO.setmode(GPIO.BCM)
GPIO.setup(GREEN_LED, GPIO.OUT)
GPIO.setup(RED_LED, GPIO.OUT)
 
GPIO.output(GREEN_LED, GPIO.LOW)
GPIO.output(RED_LED, GPIO.LOW)
 
#micro:bit シリアル
ser = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
 
#カメラ設定
picam = Picamera2(0)
config1 = picam.create_still_configuration(
    transform=Transform(hflip=False, vflip=False)
)
picam.configure(config1)
 
print("待機中...")
 
try:
    while True:
        line = ser.readline().decode('utf-8').strip()
 
        if line == "DETECT":
            print("検知 → 撮影開始")
 
            #カメラ起動：緑LED ON
            GPIO.output(GREEN_LED, GPIO.HIGH)
            picam.start()
            time.sleep(2)
 
            #撮影中：赤LED ON、緑OFF
            GPIO.output(GREEN_LED, GPIO.LOW)
            GPIO.output(RED_LED, GPIO.HIGH)
 
            filename = "camera_image.jpg"
            picam.capture_file(filename)
 
            #撮影終了
            GPIO.output(RED_LED, GPIO.LOW)
            picam.stop()
 
            print(f"写真を撮影し、{filename}に保存しました。")
 
            # Webhook送信
            url = "https://webhook.site/56cd519f-06fe-495c-88a2-1579a1aaaa16"
 
            with open(filename, "rb") as f:
                files = {"image": (filename, f, "image/jpeg")}
                res = requests.post(url, files=files)
 
            print("status:", res.status_code)
            print(res.text)
 
            #連続検知防止
            time.sleep(5)
 
except KeyboardInterrupt:
    print("終了します")
 
finally:
    GPIO.cleanup()
    ser.close()