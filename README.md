# 厂区固定路线无人物流车智驾系统

## 项目概述
本项目实现厂区内固定路线的无人物流车自动驾驶功能，基于 ROS 2 Humble 开发。

## 系统架构
```
传感器层: LiDAR + IMU + 轮速计 + 毫米波雷达
    ↓
算法层: 建图定位 + 规划控制 + 感知避障 + 安全管理
    ↓
执行层: 底盘控制
```

## 核心功能
- ✅ LiDAR/IMU SLAM 建图
- ✅ 点云地图定位 (NDT/ICP)
- ✅ 固定路线循迹 (Pure Pursuit)
- ✅ 毫米波雷达避障停车
- ✅ 紧急停车与遥控接管
- ✅ 系统状态机管理

## 目录结构
```
autonomous_logistics_vehicle/
├── src/
│   ├── drivers/          # 传感器驱动
│   ├── localization/     # 定位模块
│   ├── planning/         # 规划控制模块
│   ├── perception/       # 感知避障模块
│   └── safety/           # 安全管理模块
├── config/
│   └── params.yaml       # 参数配置文件
├── launch/
│   └── autonomous_system.launch.py  # 启动文件
├── msg/                  # 自定义消息
├── CMakeLists.txt
├── package.xml
├── API_INTERFACE_DOCUMENT.md      # 接口文档
├── REQUIREMENTS_SPECIFICATION.md  # 需求说明
└── README.md
```

## 环境要求
- **操作系统**: Ubuntu 22.04 LTS
- **ROS 版本**: ROS 2 Humble
- **Python**: ≥ 3.10
- **依赖库**: PCL, Eigen, OpenCV

## 安装步骤

### 1. 安装 ROS 2 Humble
```bash
# 添加ROS 2源
sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

sudo apt install software-properties-common
sudo add-apt-repository universe

sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt upgrade

# 安装ROS 2 Humble桌面版
sudo apt install ros-humble-desktop

# 安装开发工具
sudo apt install ros-dev-tools
```

### 2. 安装依赖
```bash
sudo apt install -y \
  ros-humble-tf2-tools \
  ros-humble-rviz2 \
  ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher \
  python3-colcon-common-extensions \
  python3-rosdep \
  libpcl-dev \
  libeigen3-dev
```

### 3. 创建工作空间并编译
```bash
# 创建工作空间
mkdir -p ~/autonomous_ws/src
cd ~/autonomous_ws/src

# 克隆本项目（或复制项目文件）
# git clone <repository_url>

# 编译
cd ~/autonomous_ws
colcon build --symlink-install

# 配置环境
echo "source ~/autonomous_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

## 使用方法

### 1. 配置参数
编辑配置文件 `config/params.yaml`，设置：
- 点云地图路径
- 固定路线 waypoints 文件路径
- 传感器外参
- 控制参数

### 2. 启动系统
```bash
# 启动完整系统
ros2 launch autonomous_logistics_vehicle autonomous_system.launch.py

# 或分别启动各模块
ros2 run autonomous_logistics_vehicle localization_node.py
ros2 run autonomous_logistics_vehicle planning_control_node.py
ros2 run autonomous_logistics_vehicle obstacle_avoidance_node.py
ros2 run autonomous_logistics_vehicle safety_manager_node.py
```

### 3. 查看系统状态
```bash
# 查看topic列表
ros2 topic list

# 查看系统状态
ros2 topic echo /system/state

# 查看定位位姿
ros2 topic echo /localization/pose

# 查看TF树
ros2 run tf2_tools view_frames
```

### 4. 录制数据
```bash
# 录制所有topic
ros2 bag record -a -o factory_route_$(date +%Y%m%d_%H%M%S)

# 录制关键topic
ros2 bag record \
  /lidar/points \
  /imu/data \
  /odom/wheel \
  /radar/front/objects \
  /localization/pose \
  /control/command \
  /tf /tf_static
```

### 5. 回放数据
```bash
ros2 bag play factory_route_20260513_143000.db3 --clock
```

## 开发流程

### 阶段1: 传感器验证
1. 启动传感器驱动
2. 在 RViz2 中查看数据
3. 验证 TF 坐标系
4. 录制测试数据

### 阶段2: 建图定位
1. 录制建图数据
2. 运行 SLAM 建图
3. 保存点云地图
4. 测试定位精度

### 阶段3: 规划控制
1. 定义固定路线
2. 实现路径跟踪
3. 调优控制参数
4. 短距离测试

### 阶段4: 感知避障
1. 集成毫米波雷达
2. 实现危险区判断
3. 测试避障停车
4. 调优避障参数

### 阶段5: 系统集成
1. 集成所有模块
2. 实现状态机
3. 测试急停功能
4. 完整路线测试

## 调试工具

### RViz2 可视化
```bash
rviz2
```
添加显示项：
- PointCloud2: `/lidar/points`
- PoseStamped: `/localization/pose`
- Path: `/planning/waypoints`
- TF: 显示坐标系

### 日志查看
```bash
# 查看节点日志
ros2 run rqt_console rqt_console

# 查看特定节点日志
ros2 node info /localization_node
```

### 参数调整
```bash
# 查看参数
ros2 param list /planning_control_node

# 设置参数
ros2 param set /planning_control_node target_velocity 1.5

# 保存参数
ros2 param dump /planning_control_node > params_backup.yaml
```

## 常见问题

### Q1: 定位精度不足
**解决方案**:
- 检查点云地图质量
- 增加 IMU 融合
- 调整 NDT 参数
- 优化地图分辨率

### Q2: 控制震荡
**解决方案**:
- 减小前视距离
- 增加平滑滤波
- 调整控制增益
- 降低目标速度

### Q3: 雷达误检
**解决方案**:
- 调整危险区大小
- 增加目标跟踪
- 设置合理阈值
- 增加滤波算法

### Q4: 传感器掉线
**解决方案**:
- 检查硬件连接
- 增加超时检测
- 实现故障降级
- 添加冗余传感器

## 性能指标
- 定位精度: 横向 < 0.2m, 纵向 < 0.3m
- 控制精度: 横向偏差 < 0.5m
- 避障成功率: ≥ 99.9%
- 系统延迟: < 100ms
- 连续运行: ≥ 8小时

## 安全注意事项
⚠️ **重要提示**:
1. 首次测试必须在封闭场地进行
2. 确保遥控器随时可接管
3. 设置物理急停按钮
4. 低速测试后再提高速度
5. 定期检查传感器状态

## 文档
- [接口文档](API_INTERFACE_DOCUMENT.md)
- [需求说明](REQUIREMENTS_SPECIFICATION.md)

## 许可证
Apache-2.0

## 联系方式
- 技术支持: support@example.com
- 问题反馈: issues@example.com