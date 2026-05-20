import paho.mqtt.client as mqtt
import time

def on_connect(client, userdata, flags, rc):
    print(f"Test Connection Result: {rc}")

client = mqtt.Client()
client.on_connect = on_connect

print("Connecting to 192.168.137.134...")
try:
    client.connect("192.168.137.134", 1883, 10)
    client.loop_start()
    time.sleep(5)
    client.loop_stop()
except Exception as e:
    print(f"Error during test: {e}")
