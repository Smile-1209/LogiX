import paho.mqtt.client as mqtt
import time
import json
import threading
import RPi.GPIO as GPIO
from RPLCD.i2c import CharLCD
import adafruit_dht # 최신 라이브러리
import board        # 핀 정의용

# DHT22 객체 생성 (GPIO 4번)
dht_device = adafruit_dht.DHT22(board.D4)

# 핀 설정
PIN_BUZZER = 18
PIN_LED_R = 23
PIN_LED_G = 24
PIN_BUTTON = 25
PIN_LDR = 17 # 조도(LDR)

# 글로벌 상태
latest_temp = 0
latest_humi = 0
alert_active = False

# LCD 설정 (주소 확인 필요: 0x27 or 0x3f)
try:
    lcd = CharLCD('PCF8574', 0x27)
except:
    lcd = None
    print("[Warning] LCD not found at 0x27")

# MQTT 설정
BROKER = "127.0.0.1" 
TOPIC_SENSORS = "rpi/sensors"
TOPIC_ALERT = "rpi/alert"

def setup():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(PIN_BUZZER, GPIO.OUT)
    GPIO.setup(PIN_LED_R, GPIO.OUT)
    GPIO.setup(PIN_LED_G, GPIO.OUT)
    GPIO.setup(PIN_BUTTON, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(PIN_LDR, GPIO.IN)
    GPIO.output(PIN_BUZZER, False)

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT")
    client.subscribe(TOPIC_ALERT)

def on_message(client, userdata, msg):
    global alert_active
    payload = msg.payload.decode()
    if payload == "START": alert_active = True
    elif payload == "STOP": alert_active = False

# [중요] DHT22 읽기 전용 쓰레드 (메인 루프를 멈추지 않게 함)
def dht_thread():
    global latest_temp, latest_humi
    while True:
        try:
            t = dht_device.temperature
            h = dht_device.humidity
            if t is not None: latest_temp = t
            if h is not None: latest_humi = h
        except:
            pass # DHT 읽기 실패는 조용히 넘김
        time.sleep(3) # DHT는 너무 자주 읽으면 안 됨

def alert_logic():
    while True:
        if alert_active:
            GPIO.output(PIN_BUZZER, True)
            GPIO.output(PIN_LED_G, False)
            GPIO.output(PIN_LED_R, True)
            time.sleep(0.5)
            GPIO.output(PIN_LED_R, False)
            GPIO.output(PIN_BUZZER, False)
            time.sleep(0.5)
        else:
            GPIO.output(PIN_BUZZER, False)
            GPIO.output(PIN_LED_R, False)
            GPIO.output(PIN_LED_G, True)
            time.sleep(1)

def main_loop(client):
    print("[RPi] Main loop started")
    while True:
        try:
            # 조도는 즉시 읽기 (Digital)
            light = GPIO.input(PIN_LDR) 
            
            sensor_data = {
                "temp": latest_temp,
                "humi": latest_humi,
                "light": "Dark" if light else "Bright"
            }
            client.publish(TOPIC_SENSORS, json.dumps(sensor_data))
            print(f"[RPi] {time.strftime('%H:%M:%S')} Data: {sensor_data}")
            
            # LCD 업데이트
            if lcd:
                try:
                    lcd.clear()
                    if alert_active:
                        lcd.write_string("!!! DANGER !!!\r\nOBJECT DETECTED")
                    else:
                        lcd.write_string(f"T:{latest_temp}C H:{latest_humi}%\r\nL:{sensor_data['light']}")
                except: pass
        except Exception as e:
            print(f"[RPi] Loop Error: {e}")
        
        time.sleep(2)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect, client.on_message = on_connect, on_message
client.connect(BROKER, 1883, 60)
client.loop_start()

setup()
threading.Thread(target=dht_thread, daemon=True).start()
threading.Thread(target=alert_logic, daemon=True).start()

# 메인 루프 실행
main_loop(client)
