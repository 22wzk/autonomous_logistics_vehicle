#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from geometry_msgs.msg import PoseStamped
from autoware_auto_perception_msgs.msg import DetectedObjects
from std_msgs.msg import Float32
import numpy as np


class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')
        
        self.declare_parameter('danger_zone_length', 10.0)
        self.declare_parameter('danger_zone_width', 3.0)
        self.declare_parameter('stop_distance', 5.0)
        self.declare_parameter('slow_down_distance', 15.0)
        self.declare_parameter('slow_down_velocity', 1.0)
        self.declare_parameter('radar_timeout', 0.5)
        
        self.danger_zone_length = self.get_parameter('danger_zone_length').value
      self.danger_zone_width = self.get_parameter('danger_zone_width').value
        self.stop_distance = self.get_parameter('stop_distance').value
        self.slow_down_distance = self.get_parameter('slow_down_distance').value
      self.slow_down_velocity = self.get_parameter('slow_down_velocity').value
        self.radar_timeout = self.get_parameter('radar_timeout').value
        
        self.radar_sub = self.create_subscription(
          DetectedObjects,
            '/perception/obstacles',
          self.radar_callback,
            10)
        
        self.pose_sub = self.create_subscription(
        PoseStamped,
          '/localization/pose',
            self.pose_callback,
            10)
        
        self.danger_zone_pub = self.create_publisher(
            Bool,
          '/safety/danger_zone',
            10)
        
        self.target_velocity_pub = self.create_publisher(
            Float32,
        '/planning/target_velocity',
            10)
      
        self.current_pose = None
        self.obstacles = []
        self.last_radar_time = None
        
        self.timer = self.create_timer(0.05, self.avoidance_loop)
        
      self.get_logger().info('Obstacle avoidance node initialized')
    
    def radar_callback(self, msg):
        self.obstacles = msg.objects
        self.last_radar_time = self.get_clock().now()
    
    def pose_callback(self, msg):
        self.current_pose = msg.pose
    
    def check_danger_zone(self):
        if not self.obstacles:
        return False, float('inf')
        
        if self.last_radar_time is None:
            return False, float('inf')
        
        time_diff = (self.get_clock().now() - self.last_radar_time).nanoseconds / 1e9
        if time_diff > self.radar_timeout:
            self.get_logger().warn('Radar data timeout')
         return False, float('inf')
        
        min_distance = float('inf')
        danger_detected = False
        
        for obstacle in self.obstacles:
          x = obstacle.kinematics.pose_with_covariance.pose.position.x
            y = obstacle.kinematics.pose_with_covariance.pose.position.y
            
            if (0 < x < self.danger_zone_length and 
                abs(y) < self.danger_zone_width / 2):
            danger_detected = True
                distance = np.sqrt(x**2 + y**2)
           min_distance = min(min_distance, distance)
        
        return danger_detected, min_distance
    
    def avoidance_loop(self):
      danger_detected, min_distance = self.check_danger_zone()
        
        danger_msg = Bool()
        danger_msg.data = danger_detected
        self.danger_zone_pub.publish(danger_msg)
        
        velocity_msg = Float32()
        
        if min_distance < self.stop_distance:
            velocity_msg.data = 0.0
            self.get_logger().warn(f'Obstacle at {min_distance:.2f}m - STOP')
        elif min_distance < self.slow_down_distance:
            velocity_msg.data = self.slow_down_velocity
         self.get_logger().info(f'Obstacle at {min_distance:.2f}m - SLOW DOWN')
        else:
            velocity_msg.data = self.get_parameter('target_velocity').value
        
        self.target_velocity_pub.publish(velocity_msg)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
      pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()