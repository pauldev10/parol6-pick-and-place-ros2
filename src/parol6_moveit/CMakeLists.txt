cmake_minimum_required(VERSION 3.22)
project(parol6_moveit)

find_package(ament_cmake REQUIRED)

ament_package()

install(DIRECTORY config DESTINATION share/${PROJECT_NAME})

