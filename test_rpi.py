import RPi.GPIO as GPIO
import time

# 테스트할 핀들
PINS = {'Buzzer': 18, 'LED_Red': 23, 'LED_Green': 24, 'Button': 25}

GPIO.setmode(GPIO.BCM)
for name, pin in PINS.items():
    if name == 'Button':
        GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    else:
        GPIO.setup(pin, GPIO.OUT)

print("--- 하드웨어 테스트 시작 ---")
try:
    print("1. Red LED 2초간 ON")
    GPIO.output(PINS['LED_Red'], True)
    time.sleep(2)
    GPIO.output(PINS['LED_Red'], False)

    print("2. Green LED 2초간 ON")
    GPIO.output(PINS['LED_Green'], True)
    time.sleep(2)
    GPIO.output(PINS['LED_Green'], False)

    print("3. 부저 0.5초간 울림")
    GPIO.output(PINS['Buzzer'], True)
    time.sleep(0.5)
    GPIO.output(PINS['Buzzer'], False)

    print("4. 버튼 테스트: 버튼을 눌러보세요 (10초 대기)")
    end_time = time.time() + 10
    while time.time() < end_time:
        if GPIO.input(PINS['Button']) == GPIO.LOW:
            print(">> 버튼 눌림 감지!")
            break
        time.sleep(0.1)

finally:
    GPIO.cleanup()
    print("테스트 종료 및 GPIO 초기화 완료")
