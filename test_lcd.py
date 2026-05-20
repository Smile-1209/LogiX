# LCD 테스트 전용 코드 (16x2 I2C 방식)
# 라이브러리 설치 필요: pip install RPLCD smbus2
from RPLCD.i2c import CharLCD
import time

# LCD 설정 (주소 0x27, 보통 16x2는 0x27 혹은 0x3f입니다)
try:
    lcd = CharLCD('PCF8574', 0x27)
    
    print("LCD에 메시지를 출력합니다...")
    lcd.clear()
    lcd.write_string("Hello, LiDAR!")
    lcd.cursor_pos = (1, 0) # 2행 0열로 이동
    lcd.write_string("System Ready")
    
    time.sleep(5)
    print("테스트 완료")
    lcd.clear()
    
except Exception as e:
    print(f"에러 발생: {e}")
    print("팁: sudo i2cdetect -y 1 로 주소를 확인하고 0x27 부분을 수정해 보세요.")
