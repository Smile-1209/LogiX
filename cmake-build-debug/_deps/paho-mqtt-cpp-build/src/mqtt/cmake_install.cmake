# Install script for directory: C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "C:/Program Files (x86)/LiDAR_test")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Debug")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set path to fallback-tool for dependency-resolution.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "C:/Program Files/JetBrains/CLion 2026.1/bin/mingw/bin/objdump.exe")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/mqtt" TYPE FILE FILES
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/async_client.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/buffer_ref.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/buffer_view.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/callback.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/client.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/connect_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/create_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/delivery_token.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/disconnect_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/exception.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/export.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/iaction_listener.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/iasync_client.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/iclient_persistence.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/message.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/platform.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/properties.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/response_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/server_response.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/ssl_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/string_collection.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/subscribe_options.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/thread_queue.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/token.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/topic.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/types.h"
    "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-src/src/mqtt/will_options.h"
    )
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "C:/Users/USER/Desktop/26.1/LiDAR_test/cmake-build-debug/_deps/paho-mqtt-cpp-build/src/mqtt/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
