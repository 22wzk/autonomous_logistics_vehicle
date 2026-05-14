# 厂区固定路线无人物流车智驾系统 - 详细实现指南

## 文档目的
本文档旨在帮助开发者从零开始理解并实现本项目，按照模块化的方式逐步介绍每个组件的功能、代码逻辑和实现步骤。

---

## 一、项目总览

### 1.1 项目定位
这是一个基于 **ROS 2 Humble** 的厂区无人物流车自动驾驶系统，核心场景是：
- 在封闭厂区内沿固定路线行驶
- 低速运行（≤ 5 m/s，约 18 km/h）
- 遇到障碍物时减速或停车
- 支持遥控器手动接管和紧急停车

### 1.2 技术栈
| 技术 | 用途 |
|------|------|
| ROS 2 Humble | 机器人中间件，节点通信 |
| Python 3.10+ | 算法节点实现 |
| Open3D | 点云地图处理 |
| NumPy | 数学计算 |
| Autoware 消息 | 标准化控制/感知接口 |
| PCL / Eigen | 点云处理（C++扩展用） |

### 1.3 系统数据流
```
传感器数据采集
    ↓
LiDAR + IMU + 轮速计 → 定位模块（NDT匹配） → 输出车辆位姿
    ↓                                      ↓
毫米波雷达 → 感知避障模块 → 危险区判断 → 目标速度调整
    ↓                                     ↓
                规划控制模块（Pure Pursuit） ← 位姿 + 目标速度
                    ↓
                  底盘控制命令（转角 + 速度）
                 ↓
              安全管理模块（状态机监控）
```

### 1.4 目录结构详解
```
autonomous_logistics_vehicle/
├── src/                      # 源代码目录
│   ├── localization/             # 定位模块
│   │   ├── localization_node.py  # 核心定位节点（NDT点云匹配）
│   │   └── map_processor.py      # 点云地图预处理工具
│   ├── planning/                 # 规划控制模块
│   │   ├── planning_control_node.py  # Pure Pursuit路径跟踪
│   │   └── waypoint_generator.py     # 路径点生成工具
│   ├── perception/            # 感知避障模块
│   │   └── obstacle_avoidance_node.py  # 毫米波雷达避障
│   └── safety/                   # 安全管理模块
│       ├── safety_manager_node.py      # 系统状态机
│       └── system_health_monitor.py    # 健康监控
├── config/
│   └── params.yaml           # 全局参数配置
├── launch/
│   └── autonomous_system.launch.py  # 一键启动文件
├── msg/                        # 自定义ROS消息
│   ├── RadarTrack.msg            # 单个雷达目标
│   └── RadarTracks.msg           # 雷达目标列表
├── scripts/
│   └── start_system.sh           # Shell启动脚本
├── CMakeLists.txt              # CMake构建配置
└── package.xml                   # ROS2包依赖声明
```

---

## 二、环境搭建（阶段0）

### 2.1 安装 ROS 2 Humble
