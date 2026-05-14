#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import PointCloud2, Imu
from nav_msgs.msg import Odometry
import time


class SafetyManagerNode(Node):
  def __init__(self):
        super().__init__('safety_manager_node')
        
        self.declare_parameter('localization_timeout', 1.0)
        self.declare_parameter('sensor_timeout', 2.0)
        self.declare_parameter('control_timeout', 0.5)
        
        self.localization_timeout = self.get_parameter('localization_timeout').value
        self.sensor_timeout = self.get_parameter('sensor_timeout').value
        self.control_timeout = self.get_parameter('control_timeout').value
        
        self.localization_status_sub = self.create_subscription(
          String,
            '/localization/status',
        self.localization_status_callback,
            10)
        
        self.manual_override_sub = self.create_subscription(
      Bool,
        '/safety/manual_override',
            self.manual_override_callback,
            10)
        
        self.emergency_stop_sub = self.create_subscription(
            Bool,
            '/safety/emergency_stop',
            self.emergency_stop_callback,
            10)
        
     self.lidar_sub = self.create_subscription(
          PointCloud2,
            '/lidar/points',
            self.lidar_callback,
            10)
        
        self.imu_sub = self.create_subscription(
            Imu,
            '/imu/data',
            self.imu_callback,
            10)
        
        self.system_state_pub = self.create_publisher(
            String,
            '/system/state',
            10)
        
        self.emergency_stop_pub = self.create_publisher(
            Bool,
            '/safety/emergency_stop',
       10)
        
        self.system_state = "IDLE"
        self.localization_status = "INITIALIZING"
        self.manual_override = False
        self.emergency_stop = False
        
    self.last_lidar_time = None
        self.last_imu_time = None
        self.last_localization_time = None
        
        self.timer = self.create_timer(0.1, self.safety_check_loop)
        
        self.get_logger().info('Safety manager node initialized')
    
    def localization_status_callback(self, msg):
      self.localization_status = msg.data
        self.last_localization_time = time.time()
    
    def manual_override_callback(self, msg):
        self.manual_override = msg.data
        if self.manual_override:
          self.system_state = "MANUAL"
            self.get_logger().info('Manual override activated')
    
    def emergency_stop_callback(self, msg):
        if msg.data:
            self.trigger_emergency_stop("External emergency stop command")
    
    def lidar_callback(self, msg):
        self.last_lidar_time = time.time()
    
    def imu_callback(self, msg):
        self.last_imu_time = time.time()
    
    def trigger_emergency_stop(self, reason):
        self.emergency_stop = True
        self.system_state = "EMERGENCY_STOP"
        self.get_logger().error(f'EMERGENCY STOP: {reason}')
        
        stop_msg = Bool()
        stop_msg.data = True
        self.emergency_stop_pub.publish(stop_msg)
    
    def check_sensor_health(self):
        current_time = time.time()
        
        if self.last_lidar_time is None:
            return False, "LiDAR not initialized"
        
        if current_time - self.last_lidar_time > self.sensor_timeout:
            return False, "LiDAR timeout"
        
        if self.last_imu_time is None:
          return False, "IMU not initialized"
        
        if current_time - self.last_imu_time > self.sensor_timeout:
            return False, "IMU timeout"
        
        return True, "Sensors OK"
    
    def check_localization_health(self):
        if self.localization_status == "LOST":
            return False, "Localization lost"
        
        if self.last_localization_time is None:
            return False, "Localization not initialized"
        
        current_time = time.time()
        if current_time - self.last_localization_time > self.localization_timeout:
            return False, "Localization timeout"
        
      return True, "Localization OK"
    
    def safety_check_loop(self):
        if self.emergency_stop:
         return
        
        if self.manual_override:
            self.system_state = "MANUAL"
         state_msg = String()
            state_msg.data = self.system_state
            self.system_state_pub.publish(state_msg)
            return
      
        sensor_ok, sensor_msg = self.check_sensor_health()
        if not sensor_ok:
            self.trigger_emergency_stop(sensor_msg)
            return
        
        localization_ok, localization_msg = self.check_localization_health()
     if not localization_ok:
            self.trigger_emergency_stop(localization_msg)
            return
        
        if self.system_state == "IDLE":
            if localization_ok and sensor_ok:
             self.system_state = "AUTO_READY"
        
        state_msg = String()
        state_msg.data = self.system_state
        self.system_state_pub.publish(state_msg)


def main(args=None):
    rclpy.init(args=args)
    node = SafetyManagerNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()