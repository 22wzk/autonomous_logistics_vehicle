#!/bin/bash

echo "==============="
echo "  自动驾驶系统快速启动脚本"
echo "==============================="

source /opt/ros/humble/setup.bash
source ~/autonomous_ws/install/setup.bash

check_ros() {
    if ! command -v ros2 &> /dev/null; then
        echo "错误: ROS 2 未安装或未正确配置"
        exit 1
    fi
    echo "✓ ROS 2 环境检查通过"
}

check_workspace() {
    if [ ! -d "~/autonomous_ws/install" ]; then
        echo "错误: 工作空间未编译，请先运行 colcon build"
        exit 1
    fi
    echo "✓ 工作空间检查通过"
}

start_sensors() {
    echo ""
    echo "[1/5] 启动传感器驱动..."
    echo "请手动启动以下传感器驱动:"
    echo "  - LiDAR 驱动"
    echo "  - IMU 驱动"
    echo "  - 轮速计驱动"
    echo "  - 毫米波雷达驱动"
    echo ""
    read -p "传感器已启动? (y/n): " confirm
    if [ "$confirm" != "y" ]; then
        echo "启动取消"
     exit 0
    fi
}

start_localization() {
    echo ""
    echo "[2/5] 启动定位模块..."
    gnome-terminal -- bash -c "ros2 run autonomous_logistics_vehicle localization_node.py; exec bash"
    sleep 2
}

start_planning() {
    echo ""
    echo "[3/5] 启动规划控制模块..."
    gnome-terminal -- bash -c "ros2 run autonomous_logistics_vehicle planning_control_node.py; exec bash"
    sleep 2
}

start_perception() {
    echo ""
    echo "[4/5] 启动感知避障模块..."
    gnome-terminal -- bash -c "ros2 run autonomous_logistics_vehicle obstacle_avoidance_node.py; exec bash"
    sleep 2
}

start_safety() {
    echo ""
    echo "[5/5] 启动安全管理模块..."
    gnome-terminal -- bash -c "ros2 run autonomous_logistics_vehicle safety_manager_node.py; exec bash"
    sleep 2
}

start_rviz() {
    echo ""
    echo "启动 RViz2 可视化..."
    gnome-terminal -- bash -c "rviz2; exec bash"
}

check_ros
check_workspace
start_sensors
start_localization
start_planning
start_perception
start_safety
start_rviz

echo ""
echo "===================="
echo "  系统启动完成!"
echo "=============================="
echo ""
echo "监控命令:"
echo "  ros2 topic list        # 查看所有topic"
echo "  ros2 topic echo /system/state  # 查看系统状态"
echo "  ros2 node list             # 查看所有节点"
echo ""
echo "停止系统: Ctrl+C 或关闭所有终端窗口"
echo "