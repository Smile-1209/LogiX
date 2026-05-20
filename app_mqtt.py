import struct
import json
import threading
import time
import paho.mqtt.client as mqtt
from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'lidar_secret!'
socketio = SocketIO(app, async_mode='threading', cors_allowed_origins="*")

BATCH_INTERVAL = 0.5
MAX_PER_TYPE = 9999
imu_buffer = []
scan_buffer = []
points_3d_buffer = []  # 3D 맵용: [pts_array, ...]
imu_count = 0
scan_count = 0
buffer_lock = threading.Lock()

def flush_buffer():
    """0.5초마다 버퍼의 최근 메시지만 emit"""
    global imu_count, scan_count
    while True:
        time.sleep(BATCH_INTERVAL)
        with buffer_lock:
            payload = {
                "imu_messages": list(imu_buffer),
                "scan_messages": list(scan_buffer),
                "imu_total": imu_count,
                "scan_total": scan_count,
                "points_3d": list(points_3d_buffer),
                "rpi_sensors": latest_rpi_sensors,
                "alert_active": alert_active,
                "alert_reason_needed": alert_reason_needed,
            }
            imu_buffer.clear()
            scan_buffer.clear()
            points_3d_buffer.clear()
            imu_count = 0
            scan_count = 0
        if payload["scan_total"] > 0:
            socketio.emit('mqtt_batch', payload)
            print(f"[Batch] Emitted {payload['scan_total']} scans to Web")

# 데몬 스레드로 실행 (서버 종료 시 자동 정리)
flush_thread = threading.Thread(target=flush_buffer, daemon=True)
flush_thread.start()

# Point Type
class PointUnitree:
    def __init__(self, x, y, z, intensity, time, ring):
        self.x = x
        self.y = y
        self.z = z
        self.intensity = intensity
        self.time = time
        self.ring = ring

# Scan Type
class ScanUnitree:
    def __init__(self, stamp, id, validPointsNum, points):
        self.stamp = stamp
        self.id = id
        self.validPointsNum = validPointsNum
        self.points = points

# IMU Type
class IMUUnitree:
    def __init__(self, stamp, id, quaternion, angular_velocity, linear_acceleration):
        self.stamp = stamp
        self.id = id
        self.quaternion = quaternion
        self.angular_velocity = angular_velocity
        self.linear_acceleration = linear_acceleration

# Calculate Struct Sizes
imuDataStr = "=dI4f3f3f"
imuDataSize = struct.calcsize(imuDataStr)

pointDataStr = "=fffffI"
pointSize = struct.calcsize(pointDataStr)

scanDataStr = "=dII" + 120 * "fffffI"
scanDataSize = struct.calcsize(scanDataStr)

# MQTT Settings
BROKER_ADDRESS = "192.168.137.134"
PORT = 1883
TOPIC_SENSORS = "rpi/sensors"
TOPIC_ALERT = "rpi/alert"

latest_rpi_sensors = None
alert_active = False
alert_reason_needed = False

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with result code {rc}")
    client.subscribe("unilidar/imu")
    client.subscribe("unilidar/scan")
    client.subscribe(TOPIC_SENSORS)
    client.subscribe(TOPIC_ALERT)

def on_message(client, userdata, msg):
    global latest_rpi_sensors, alert_active, alert_reason_needed
    data = msg.payload

    # RPi 센서 데이터 처리 (JSON)
    if msg.topic == TOPIC_SENSORS:
        try:
            latest_rpi_sensors = json.loads(data.decode())
            print(f"[MQTT] Received RPi Sensors: {latest_rpi_sensors}")
        except: pass
        return

    if msg.topic == TOPIC_ALERT:
        val = data.decode()
        if val == "START": alert_active = True
        elif val == "STOP": alert_active = False; alert_reason_needed = True
        return

    # 4 bytes for msgType, 4 bytes for length
    if len(data) < 8:
        return
        
    msgType = struct.unpack("=I", data[:4])[0]
    
    if msgType == 101:  # IMU Message
        length = struct.unpack("=I", data[4:8])[0]
        imuData = struct.unpack(imuDataStr, data[8:8+imuDataSize])
        imuMsg = IMUUnitree(imuData[0], imuData[1], imuData[2:6], imuData[6:9], imuData[9:12])

        imu_dict = {
            "type": "IMU",
            "stamp": imuMsg.stamp,
            "id": imuMsg.id,
            "quaternion": imuMsg.quaternion,
            "angular_velocity": imuMsg.angular_velocity,
            "linear_acceleration": imuMsg.linear_acceleration
        }
        
        global latest_imu_quat, latest_imu_acc
        latest_imu_quat = imu_dict["quaternion"]
        latest_imu_acc = imu_dict["linear_acceleration"]
        
        # 버퍼에 추가 (최근 MAX_PER_TYPE개만 유지)
        with buffer_lock:
            global imu_count
            imu_count += 1
            imu_buffer.append(imu_dict)
            if len(imu_buffer) > MAX_PER_TYPE:
                imu_buffer.pop(0)

    elif msgType == 102:  # Scan Message
        length = struct.unpack("=I", data[4:8])[0]
        stamp = struct.unpack("=d", data[8:16])[0]
        id = struct.unpack("=I", data[16:20])[0]
        validPointsNum = struct.unpack("=I", data[20:24])[0]
        scanPoints = []
        pointStartAddr = 24
        for i in range(validPointsNum):
            pointData = struct.unpack(pointDataStr, data[pointStartAddr: pointStartAddr+pointSize])
            pointStartAddr = pointStartAddr + pointSize
            point = PointUnitree(*pointData)
            scanPoints.append(point)
        scanMsg = ScanUnitree(stamp, id, validPointsNum, scanPoints)

        # Take only up to 5 points to save network bandwidth for web visualization
        points_list = []
        for i in range(min(5, scanMsg.validPointsNum)):
            p = scanMsg.points[i]
            points_list.append({
                "x": round(p.x, 3), "y": round(p.y, 3), "z": round(p.z, 3),
                "intensity": round(p.intensity, 1), "time": p.time, "ring": p.ring
            })
            
        scan_dict = {
            "type": "SCAN",
            "stamp": scanMsg.stamp,
            "id": scanMsg.id,
            "validPointsNum": scanMsg.validPointsNum,
            "points_preview": points_list
        }
        
        # 버퍼에 추가 (최근 MAX_PER_TYPE개만 유지)
        with buffer_lock:
            global scan_count
            scan_count += 1
            scan_buffer.append(scan_dict)
            if len(scan_buffer) > MAX_PER_TYPE:
                scan_buffer.pop(0)
            # 3D용: 포인트 그룹만 추가
            current_scan_pts = []
            for p in scanMsg.points[:scanMsg.validPointsNum]:
                current_scan_pts.append([round(p.x, 3), round(p.y, 3), round(p.z, 3), round(p.intensity, 1)])
            
            points_3d_buffer.append(current_scan_pts)

import os

ROI_CONFIG_FILE = "roi_config.json"

@app.route('/save_roi', methods=['POST'])
def save_roi():
    try:
        from flask import request
        data = request.json
        with open(ROI_CONFIG_FILE, 'w') as f:
            json.dump(data, f)
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

@app.route('/get_roi')
def get_roi():
    if os.path.exists(ROI_CONFIG_FILE):
        with open(ROI_CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/3d')
def view_3d():
    return render_template('3d.html')

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

print(f"Connecting to MQTT Broker {BROKER_ADDRESS}:{PORT}...")
try:
    client.connect(BROKER_ADDRESS, PORT, 60)
    # Start MQTT loop in a background thread continuously
    client.loop_start()  
except Exception as e:
    print(f"MQTT Connection Failed: {e}")

if __name__ == '__main__':
    print("Starting Flask-SocketIO Web Server on http://0.0.0.0:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
