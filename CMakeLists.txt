cmake_minimum_required(VERSION 3.14)
project(LiDAR_test)

set(CMAKE_POLICY_VERSION_MINIMUM 3.5)

set(CMAKE_CXX_STANDARD 14)

include(FetchContent)

# Fetch Paho MQTT C++ library
FetchContent_Declare(
    paho-mqtt-cpp
    GIT_REPOSITORY https://github.com/eclipse/paho.mqtt.cpp.git
    GIT_TAG        v1.3.2
)
set(PAHO_BUILD_DOCUMENTATION FALSE CACHE BOOL "Disable docs" FORCE)
set(PAHO_BUILD_SAMPLES FALSE CACHE BOOL "Disable samples" FORCE)
set(PAHO_BUILD_TESTS FALSE CACHE BOOL "Disable tests" FORCE)
set(PAHO_WITH_MQTT_C TRUE CACHE BOOL "Build with MQTT C" FORCE)
set(PAHO_WITH_SSL OFF CACHE BOOL "Disable SSL" FORCE)
set(PAHO_BUILD_SHARED OFF CACHE BOOL "Build static" FORCE)
set(PAHO_BUILD_STATIC ON CACHE BOOL "Build static" FORCE)
set(PAHO_ENABLE_TESTING OFF CACHE BOOL "Disable C tests" FORCE)
FetchContent_MakeAvailable(paho-mqtt-cpp)

add_executable(LiDAR_test unlidar_publisher_mqtt.cpp)

# SDK 경로 설정 (실제 설치된 경로로 수정하세요)
include_directories("C:/Program Files/unitree_lidar_sdk 1.0.10/include")

# 라이브러리 연결
target_link_libraries(LiDAR_test 
    PRIVATE
    paho-mqttpp3-static
    paho-mqtt3a-static
    "C:/Program Files/unitree_lidar_sdk 1.0.10/lib/libunitree_lidar_sdk.a"
)

if(WIN32)
    target_link_libraries(LiDAR_test PRIVATE ws2_32)
endif()