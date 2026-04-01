/**********************************************************************
 Copyright (c) 2020-2023, Unitree Robotics.Co.Ltd. All rights reserved.
 ***********************************************************************/
#include <cstring>
#include <iostream>
#include <string>
#include <mqtt/async_client.h>
#include <thread>
#include <chrono>
#include "unitree_lidar_sdk.h"

using namespace unitree_lidar_sdk;

template <typename DataStruct>
uint32_t dataStructToUDPBuffer(const DataStruct &data, uint32_t msgType, char *buffer) {
    uint32_t length = sizeof(DataStruct);
    memcpy(buffer, &msgType, 4);
    memcpy(buffer + 4, &length, 4);
    memcpy(buffer + 8, &data, length);
    return 8 + length;
}

// MQTT 설정 상수
const std::string CLIENT_ID("unitree_lidar_publisher");
const std::string TOPIC_IMU("unilidar/imu");
const std::string TOPIC_SCAN("unilidar/scan");
const int QOS = 0; // LiDAR 데이터 특성상 속도를 위해 QoS 0 사용

int main(int argc, char *argv[])
{
  // 설정 변수
  std::string serial_port;
  std::string broker_address; // 예: tcp://localhost:1883

  if (argc == 2)
  {
    serial_port = argv[1];
    broker_address = "tcp://127.0.0.1:1883";
  }
  else if (argc == 3)
  {
    serial_port = argv[1];
    broker_address = argv[2];
    if (broker_address.find("tcp://") == std::string::npos) {
        broker_address = "tcp://" + broker_address;
    }
  }
  else
  {
    std::cout << "usage: this_executable <serial_port> <broker_address>" << std::endl;
    std::cout << "Input Serial Port: ";
    std::cin >> serial_port;
    std::cout << "Input Broker Address (e.g., 127.0.0.1:1883): ";
    std::cin >> broker_address;
    if (broker_address.find("tcp://") == std::string::npos) {
        broker_address = "tcp://" + broker_address;
    }
  }

  // 1. MQTT 클라이언트 초기화 및 연결
  mqtt::async_client client(broker_address, CLIENT_ID);
  mqtt::connect_options connOpts;
  connOpts.set_keep_alive_interval(20);
  connOpts.set_clean_session(true);

  try {
    std::cout << "Connecting to MQTT broker at " << broker_address << "..." << std::endl;
    client.connect(connOpts)->wait();
    std::cout << "Connected successfully!" << std::endl;
  } catch (const mqtt::exception& exc) {
    std::cerr << "MQTT Connection Error: " << exc.what() << std::endl;
    return -1;
  }

  // 2. Lidar 객체 초기화
  UnitreeLidarReader *lreader = createUnitreeLidarReader();
  int cloud_scan_num = 1;
  if (lreader->initialize(cloud_scan_num, serial_port))
  {
    printf("Unilidar initialization failed!\n");
    exit(-1);
  }

  lreader->setLidarWorkingMode(NORMAL);

  // 버전 확인 로직
  while (true)
  {
    if (lreader->runParse() == VERSION)
    {
      printf("lidar firmware version = %s\n", lreader->getVersionOfFirmware().c_str());
      break;
    }
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }

  // 데이터 파싱 변수
  MessageType result;
  PointCloudUnitree cloudMsg;
  ScanUnitree scanMsg;
  char buffer[65535]; // MQTT 메시지 크기 고려 (필요시 조절)
  uint32_t length = 0;
  uint32_t imuMsgType = 101;
  uint32_t scanMsgType = 102;

  printf("Starting data transmission via MQTT...\n");
  
  while (true)
  {
    result = lreader->runParse();

    switch (result)
    {
    case IMU:
      // 기존 SDK 함수를 사용하여 구조체를 버퍼로 변환
      length = dataStructToUDPBuffer<IMUUnitree>(lreader->getIMU(), imuMsgType, buffer);
      // MQTT 발행 (Publish)
      client.publish(TOPIC_IMU, buffer, length, QOS, false);
      break;

    case POINTCLOUD:
      cloudMsg = lreader->getCloud();
      scanMsg.id = cloudMsg.id;
      scanMsg.stamp = cloudMsg.stamp;
      scanMsg.validPointsNum = cloudMsg.points.size();
      memcpy(scanMsg.points, cloudMsg.points.data(), cloudMsg.points.size() * sizeof(PointUnitree));

      length = dataStructToUDPBuffer<ScanUnitree>(scanMsg, scanMsgType, buffer);
      // MQTT 발행 (Publish)
      client.publish(TOPIC_SCAN, buffer, length, QOS, false);
      break;

    default:
      break;
    }

    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }

  // 연결 종료
  client.disconnect()->wait();
  return 0;
}