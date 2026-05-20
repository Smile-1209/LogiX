import struct
import json
import threading
import time
import paho.mqtt.client as mqtt
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import os
from datetime import datetime, timedelta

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
    """1초마다 버퍼의 최근 메시지만 emit"""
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
            }
            imu_buffer.clear()
            scan_buffer.clear()
            points_3d_buffer.clear()
            imu_count = 0
            scan_count = 0
        if payload["imu_total"] > 0 or payload["scan_total"] > 0:
            socketio.emit('mqtt_batch', payload)
            print(f"[Batch] IMU: {payload['imu_total']}개, SCAN: {payload['scan_total']}개 → 웹 전송")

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
BROKER_ADDRESS = "127.0.0.1"
PORT = 1883

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with result code {rc}")
    client.subscribe("unilidar/imu")
    client.subscribe("unilidar/scan")

def on_message(client, userdata, msg):
    data = msg.payload
    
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

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/3d')
def view_3d():
    return render_template('3d.html')

ROI_CONFIG_FILE = 'roi_config.json'

@app.route('/api/roi', methods=['GET'])
def get_roi():
    if os.path.exists(ROI_CONFIG_FILE):
        try:
            with open(ROI_CONFIG_FILE, 'r') as f:
                return jsonify(json.load(f))
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({})

@app.route('/api/roi', methods=['POST'])
def save_roi():
    try:
        data = request.json
        with open(ROI_CONFIG_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

LOGS_FILE = 'detection_logs.json'

@app.route('/api/logs', methods=['GET'])
def get_logs():
    if os.path.exists(LOGS_FILE):
        try:
            with open(LOGS_FILE, 'r') as f:
                return jsonify(json.load(f))
        except Exception:
            return jsonify([])
    return jsonify([])

@app.route('/api/logs', methods=['POST'])
def add_log():
    try:
        data = request.json
        # 저장 시각 추가 (ISO 8601)
        if 'full_timestamp' not in data:
            data['full_timestamp'] = datetime.utcnow().isoformat() + 'Z'
            
        logs = []
        if os.path.exists(LOGS_FILE):
            try:
                with open(LOGS_FILE, 'r') as f:
                    logs = json.load(f)
            except Exception:
                logs = []
        
        logs.append(data)
        # 200개까지만 유지 (안전장치)
        if len(logs) > 200:
            logs = logs[-200:]
            
        with open(LOGS_FILE, 'w') as f:
            json.dump(logs, f, indent=4)
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def cleanup_old_logs():
    """14일 이상 된 로그 삭제"""
    if not os.path.exists(LOGS_FILE):
        return
    
    try:
        print("[Cleanup] Running daily log cleanup...")
        with open(LOGS_FILE, 'r') as f:
            logs = json.load(f)
        
        now = datetime.utcnow()
        retention_period = timedelta(days=14)
        
        new_logs = []
        for log in logs:
            try:
                # full_timestamp가 없으면 유지하거나 현재 시간 기준으로 처리
                if 'full_timestamp' in log:
                    log_time = datetime.fromisoformat(log['full_timestamp'].replace('Z', '+00:00'))
                    if now - log_time.replace(tzinfo=None) < retention_period:
                        new_logs.append(log)
                else:
                    new_logs.append(log) # 구형 포맷은 일단 유지
            except Exception:
                new_logs.append(log)
        
        if len(logs) != len(new_logs):
            with open(LOGS_FILE, 'w') as f:
                json.dump(new_logs, f, indent=4)
            print(f"[Cleanup] Removed {len(logs) - len(new_logs)} old log entries.")
        else:
            print("[Cleanup] No old logs to remove.")
            
    except Exception as e:
        print(f"[Cleanup] Error: {e}")

def daily_cleanup_scheduler():
    """24시간마다 클린업 수행"""
    # 서버 시작 시 즉시 한 번 수행
    cleanup_old_logs()
    while True:
        # 24시간 대기 (초 단위)
        time.sleep(24 * 3600)
        cleanup_old_logs()

# 클린업 스레드 시작
cleanup_thread = threading.Thread(target=daily_cleanup_scheduler, daemon=True)
cleanup_thread.start()

@app.route('/api/logs', methods=['DELETE'])
def clear_logs():
    pw = request.args.get('pw')
    if pw == '0000':
        if os.path.exists(LOGS_FILE):
            try:
                os.remove(LOGS_FILE)
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        return jsonify({"status": "success"})
    return jsonify({"status": "fail", "message": "Wrong password"}), 403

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
