# 厂区固定路线无人物流车智驾系统 - 接口文档

## 文档版本
- **版本**: v1.0
- **日期**: 2026-05-13
- **适用场景**: 厂区户外道路、固定路线、低速物流配送

---

## 1. 系统架构概述

### 1.1 系统分层
```
┌────────────────────────────────────────────────┐
│         安全管理层                      │
│  (急停、故障停车、遥控接管、日志记录)                        │
└─────────────────────────┘
         ↓                    ↓              ↓
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  建图定位层    │    │  规划控制层    │    │  感知避障层    │
└──────────────┘    └──────────────┘    └──────────────┘
         ↓                    ↓              ↓
┌─────────────────────────────────────────────┐
│                  坐标与时间同步层                  │
│         (TF树、外参标定、时间戳检查)                     │
└────────────────────────────────────────────────┘
         ↓               ↓          ↓
┌───────────────────────────────────┐
│                    传感器驱动层                     │
│  (LiDAR / IMU / 轮速计 / 毫米波雷达 / 底盘状态)              │
└────────────────────────────────────┘
```

---

## 2. ROS2 Topic 接口定义

### 2.1 传感器数据接口

#### 2.1.1 激光雷达点云
```yaml
Topic: /lidar/points
Type: sensor_msgs/msg/PointCloud2
Frequency: 10 Hz
Frame: lidar_link
Description: 激光雷达原始点云数据
```

**消息结构**:
```python
std_msgs/Header header
  uint32 seq
  time stamp
  string frame_id  # "lidar_link"
uint32 height      # 1 for unordered
uint32 width       # number of points
PointField[] fields
  string name      # "x", "y", "z", "intensity"
  uint32 offset
  uint8 datype
  uint32 count
bool is_bigendian
uint32 point_step
uint32 row_step
uint8[] data
bool is_dense
```

#### 2.1.2 IMU 数据
```yaml
Topic: /imu/data
Type: sensor_msgs/msg/Imu
Frequency: 100 Hz
Frame: imu_link
Description: IMU 原始数据（加速度、角速度、姿态）
```

**消息结构**:
```python
std_msgs/Header header
geometry_msgs/Quaternion orientation  # 姿态四元数
float64[9] orientation_covariance
geometry_msgs/Vector3 angular_velocity  # 角速度 (rad/s)
float64[9] angular_velocity_covariance
geometry_msgs/Vector3 linear_acceleration  # 线加速度 (m/s²)
float64[9] linear_acceleration_covariance
```

#### 2.1.3 轮速里程计
```yaml
Topic: /odom/wheel
Type: nav_msgs/msg/Odometry
Frequency: 50 Hz
Frame: odom
Child_frame: base_link
Description: 基于轮速计的里程计数据
```

**消息结构**:
```python
std_msgs/Header header
string child_frame_id  # "base_link"
geometry_msgs/PoseWithCovariance pose
  geometry_msgs/Pose pose
    Point position (x, y, z)
    Quaternion orientation
  float64[36] covariance
geometry_msgs/TwistWithCovariance twist
  geometry_msgs/Twist twist
    Vector3 linear (vx, vy, vz)
    Vector3 angular (wx, wy, wz)
  float64[36] covariance
```

## 2.1.4 毫米波雷达目标
```yaml
Topic: /radar/front/objects
Type: radar_msgs/msg/RadarTracks (自定义)
Frequency: 20 Hz
Frame: radar_front_link
Description: 前向毫米波雷达检测目标列表
```

**自定义消息结构** (`radar_msgs/msg/RadarTrack.msg`):
```python
std_msgs/Header header
uint32 track_id
geometry_msgs/Point position  # 相对雷达坐标系 (x, y, z)
geometry_msgs/Vector3 velocity  # 相对速度 (vx, vy, vz)
float32 rcs  # 雷达散射截面积
float32 snr  # 信噪比
uint8 status  # 0=invalid, 1=new, 2=tracked, 3=lost
```

**RadarTracks 消息**:
```python
std_msgs/Header header
RadarTrack[] tracks
```

#### 2.1.5 底盘状态
```yaml
Topic: /vehicle/status
Type: autoware_auto_vehicle_msgs/msg/VehicleStateReport (或自定义)
Frequency: 50 Hz
Description: 车辆底盘状态（速度、转角、档位、制动等）
```

**消息结构**:
```python
std_msgs/Header header
float32 vehicle_speed  # m/s
float32 steering_angle  # rad
uint8 gear  # 0=P, 1=R, 2=N, 3=D
bool brake_pressed
bool emergency_stop
float32 battery_voltage  # V
float32 battery_soc  # %
```

---

### 2.2 定位与地图接口

#### 2.1 车辆定位位姿
```yaml
Topic: /localization/pose
Type: geometry_msgs/msg/PoseStamped
Frequency: 10 Hz
Frame: map
Description: 车辆在地图坐标系中的位姿
```

**消息结构**:
```python
std_msgs/Header header
  string frame_id  # "map"
geometry_msgs/Pose pose
  Point position (x, y, z)  # 单位: m
  Quaternion orientation  # 姿态四元数
```

#### 2.2.2 定位状态
```yaml
Topic: /localization/status
Type: std_msgs/msg/String (或自定义)
Frequency: 1 Hz
Description: 定位模块健康状态
```

**状态值**:
- `"INITIALIZING"`: 初始化中
- `"LOCALIZED"`: 定位正常
- `"LOST"`: 定位丢失
- `"DEGRADED"`: 定位精度下降

#### 2.2.3 点云地图
```yaml
Topic: /map/pointcloud
Type: sensor_msgs/msg/PointCloud2
Frequency: On request (latched)
Frame: map
Description: 预先构建的点云地图
```

---

### 2.3 规划与控制接口

#### 2.3.1 固定路线 Waypoints
```yaml
Topic: /planning/waypoints
Type: nav_msgs/msg/Path
Frequency: 1 Hz (latched)
Frame: map
Description: 固定路线的路径点序列
```

**消息结构**:
```python
std_msgs/Header header
  string frame_id  # "map"
geometry_msgs/PoseStamped[] poses
  Header header
  Pose pose
    Point position (x, y, z)
    Quaternion orientation
```

#### 2.3.2 目标速度
```yaml
Topic: /planning/target_velocity
Type: std_msgs/msg/Float32
Frequency: 10 Hz
Unit: m/s
Description: 规划模块输出的目标速度
```

#### 2.3.3 车辆控制命令
```yaml
Topic: /control/command
Type: autoware_auto_control_msgs/msg/AckermannControlCommand
Frequency: 50 Hz
Description: 发送给底盘的控制指令
```

**消息结构**:
```python
std_msgs/Header header
float32 lateral_velocity  # m/s (横向速度，通常为0)
float32 longitudinal_velocity  # m/s (纵向目标速度)
float32 lateral_acceleration  # m/s² (横向加速度)
float32 longitudinal_acceleration  # m/s² (纵向加速度)
float32 steering_angle  # rad (前轮转角)
float32 steering_angle_velocity  # rad/s (转角变化率)
```

---

### 2.4 感知与避障接口

#### 2.4.1 障碍物列表
```yaml
Topic: /perception/obstacles
Type: autoware_auto_perception_msgs/msg/DetectedObjects
Frequency: 20 Hz
Frame: base_link
Description: 融合后的障碍物检测结果
```

**消息结构**:
```python
std_msgs/Header header
DetectedObject[] objects
  ObjectClassification[] classification
    uint8 label  # UNKNOWN=0, CAR=1, PEDESTRIAN=2, etc.
    float32 probability
  geometry_msgs/PoseWithCovariance kinematics
    Pose pose
    float64[36] covariance
  geometry_msgs/TwistWithCovariance velocity
  Shape shape
    uint8 type  # BOX=0, CYLINDER=1, POLYGON=2
    Polygon footprint
    geometry_msgs/Vector3 dimensions
```

#### 2.4.2 危险区状态
```yaml
Topic: /safety/danger_zone
Type: std_msgs/msg/Bool
Frequency: 20 Hz
Description: 是否有障碍物进入危险区
```

**值定义**:
- `True`: 危险区内有障碍物，需要减速/停车
- `False`: 危险区安全，可以正常行驶

---

### 2.5 安全管理接口

#### 2.5.1 系统状态
```yaml
Topic: /system/state
Type: std_msgs/msg/String
Frequency: 10 Hz
Description: 系统运行状态机
```

**状态值**:
- `"IDLE"`: 空闲待命
- `"MANUAL"`: 遥控手动模式
- `"AUTO_READY"`: 自动驾驶就绪
- `"AUTO_RUNNING"`: 自动驾驶运行中
- `"EMERGENCY_STOP"`: 紧急停车
- `"FAULT"`: 故障状态

#### 2.5.2 急停命令
```yaml
Topic: /safety/emergency_stop
Type: std_msgs/msg/Bool
Frequency: On event
Description: 紧急停车触发信号
```

#### 2.5.3 遥控接管
```yaml
Topic: /safety/manual_override
Type: std_msgs/msg/Bool
Frequency: 10 Hz
Description: 遥控器接管状态
```

**值定义**:
- `True`: 遥控器已接管，自动驾驶暂停
- `False`: 自动驾驶模式

---

## 3. TF 坐标系定义

### 3.1 坐标系树结构
```
map
 └─ odom
     └─ base_link
         ├─ lidar_link
         ├─ imu_link
         ├─ radar_front_link
         ├─ radar_rear_link (可选)
         └─ camera_link (可选)
```

### 3.2 坐标系说明

| Frame ID | Parent | 描述 | 发布者 |
|----------|--------|------|--------|
| `map` | - | 全局地图坐标系（固定） | - |
| `odom` | `map` | 里程计坐标系（连续但有漂移） | `localization_node` |
| `base_link` | `odom` | 车辆底盘中心（车辆坐标系原点） | `odom_node` |
| `lidar_link` | `base_link` | 激光雷达坐标系 | `robot_state_publisher` |
| `imu_link` | `base_link` | IMU 坐标系 | `robot_state_publisher` |
| `radar_front_link` | `base_link` | 前向毫米波雷达坐标系 | `robot_state_publisher` |

### 3.3 外参标定参数示例

**lidar_link → base_link**:
```yaml
translation: [0.0, 0.0, 1.8]  # x, y, z (m)
rotation: [0.0, 0.0, 1.0]  # qx, qy, qz, qw
```

**imu_link → base_link**:
```yaml
translation: [0.0, 0.0, 0.5]
rotation: [0.0, 0.0, 0.0, 1.0]
```

**radar_front_link → base_link**:
```yaml
translation: [2.5, 0.0, 0.5]  # 车头前方2.5m
rotation: [0.0, 0.0, 0.0, 1.0]
```

---

## 4. 服务接口定义

### 4.1 建图服务
```yaml
Service: /mapping/start
Type: std_srvs/srv/Trigger
Description: 启动 SLAM 建图
```

**Request**:
```python
# Empty
```

**Response**:
```python
bool success
string message
```

### 4.2 保存地图服务
```yaml
Service: /mapping/save_map
Type: std_srvs/srv/SetBool
Description: 保存当前点云地图
```

**Request**:
```python
bool data  # True=save, False=cancel
```

**Response**:
```python
bool success
string message  # 地图保存路径
```

### 4.3 加载地图服务
```yaml
Service: /localization/load_map
Type: std_srvs/srv/SetBool
Description: 加载预先构建的点云地图
```

### 4.4 路线加载服务
```yaml
Service: /planning/load_route
Type: std_srvs/srv/SetBool
Description: 加载固定路线 waypoints
```

---

## 5. 参数配置接口

### 5.1 定位参数
```yaml
Node: /localization_node
Parameters:
  - ndt_resolution: 1.0  # NDT 体素大小 (m)
  - ndt_step_size: 0.1  # NDT 迭代步长
  - ndt_epsilon: 0.01  # NDT 收敛阈值
  - localization_frequency: 10.0  # Hz
  - initial_pose_x: 0.0  # 初始位置 x (m)
  - initial_pose_y: 0.0  # 初始位置 y (m)
  - initial_pose_yaw: 0.0  # 初始航向角 (rad)
```

### 5.2 规划控制参数
```yaml
Node: /planning_control_node
Parameters:
  - target_velocity: 2.0  # 目标速度 (m/s)
  - lookahead_distance: 5.0  # Pure Pursuit 前视距离 (m)
  - min_lookahead: 2.0  # 最小前视距离 (m)
  - max_lookahead: 10.0  # 最大前视距离 (m)
  - wheelbase: 2.5  # 轴距 (m)
  - max_steering_angle: 0.52  # 最大转角 (rad, ~30°)
  - control_frequency: 50.0  # Hz
```

### 5.3 避障参数
```yaml
Node: /obstacle_avoidance_node
Parameters:
  - danger_zone_length: 10.0  # 危险区长度 (m)
  - danger_zone_width: 3.0  # 危险区宽度 (m)
  - stop_distance: 5.0  # 停车距离 (m)
  - slow_down_distance: 15.0  # 减速距离 (m)
  - slow_down_velocity: 1.0  # 减速目标速度 (m/s)
  - radar_timeout: 0.5  # 雷达数据超时 (s)
```

---

## 6. 日志与调试接口

### 6.1 日志 Topic
```yaml
Topic: /system/log
Type: rcl_interfaces/msg/Log
Frequency: On event
Description: 系统日志输出
```

**日志级别**:
- `DEBUG = 10`
- `INFO = 20`
- `WARN = 30`
- `ERROR = 40`
- `FATAL = 50`

### 6.2 诊断信息
```yaml
Topic: /diagnostics
Type: diagnostic_msgs/msg/DiagnosticArray
Frequency: 1 Hz
Description: 系统诊断信息
```

---

## 7. 数据录制与回放

### 7.1 录制 rosbag
```bash
ros2 bag record -a -o factory_route_$(date +%Y%m%d_%H%M%S)
```

### 7.2 回放 rosbag
```bash
ros2 bag play factory_route_20260513_143000.db3 --clock
```

### 7.3 关键 Topic 录制列表
```
/lidar/points
/imu/data
/odom/wheel
/radar/front/objects
/vehicle/status
/localization/pose
/planning/waypoints
/control/command
/tf
/tf_static
```

---

## 8. 接口使用示例

### 8.1 Python 订阅点云数据
```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2

class LidarSubscriber(Node):
    def __init__(self):
    super().__init__('lidar_subscriber')
        self.subscription = self.create_subscription(
            PointCloud2,
          '/lidar/points',
            self.listener_callback,
            10)
    
    def listener_callback(self, msg):
        self.get_logger().info(f'Received {msg.width} points')

def main():
    rclpy.init()
    node = LidarSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

### 8.2 C++ 发布控制命令
```cpp
#include "rclcpp/rclcpp.hpp"
#include "autoware_auto_control_msgs/msg/ackermann_control_command.hpp"

class ControlPublisher : public rclcpp::Node {
public:
    ControlPublisher() : Node("control_publisher") {
        publisher_ = this->create_publisher<
            autoware_auto_control_msgs::msg::AckermannControlCommand>(
            "/control/command", 10);
      timer_ = this->create_wall_timer(
            std::chrono::milliseconds(20),
            std::bind(&ControlPublisher::publish_command, this));
    }

private:
    void publish_command() {
        auto msg = autoware_auto_control_msgs::msg::AckermannControlCommand();
        msg.header.stamp = this->now();
        msg.longitudinal_velocity = 2.0;  // 2 m/s
     msg.steering_angle = 0.1;  // 0.1 rad
        publisher_->publish(msg);
    }

    rclcpp::Publisher<autoware_auto_control_msgs::msg::AckermannControlCommand>::SharedPtr publisher_;
    rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<ControlPublisher>());
    rclcpp::shutdown();
    return 0;
}
```

---

## 9. 接口版本管理

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.0 | 2026-05-13 | 初始版本，定义核心接口 |

---

## 10. 联系方式

- **技术支持**: support@example.com
- **文档维护**: docs@example.com