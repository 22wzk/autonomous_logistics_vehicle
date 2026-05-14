#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Path, Odometry
from autoware_auto_control_msgs.msg import AckermannControlCommand
from std_msgs.msg import Float32
import numpy as np
import math

class PlanningControlNode(Node):
    def __init__(self):
        super().__init__('planning_control_node')
        
        self.declare_parameter('target_velocity', 2.0)
        self.declare_parameter('lookahead_distance', 5.0)
        self.declare_parameter('min_lookahead', 2.0)
        self.declare_parameter('max_lookahead', 10.0)
        self.declare_parameter('wheelbase', 2.5)
        self.declare_parameter('max_steering_angle', 0.52)
        self.declare_parameter('control_frequency', 50.0)
        self.declare_parameter('waypoints_file', '')
        
      self.target_velocity = self.get_parameter('target_velocity').value
      self.lookahead_distance = self.get_parameter('lookahead_distance').value
        self.min_lookahead = self.get_parameter('min_lookahead').value
        self.max_lookahead = self.get_parameter('max_lookahead').value
        self.wheelbase = self.get_parameter('wheelbase').value
        self.max_steering_angle = self.get_parameter('max_steering_angle').value
        self.control_freq = self.get_parameter('control_frequency').value
        self.waypoints_file = self.get_parameter('waypoints_file').value
        
     self.pose_sub = self.create_subscription(
            PoseStamped,
      '/localization/pose',
            self.pose_callback,
            10)
        
        self.velocity_sub = self.create_subscription(
          Float32,
            '/planning/target_velocity',
         self.velocity_callback,
      10)
        
        self.waypoints_pub = self.create_publisher(
            Path,
            '/planning/waypoints',
            10)
        
        self.control_pub = self.create_publisher(
            AckermannControlCommand,
        '/control/command',
          10)
        
        self.current_pose = None
        self.waypoints = []
        self.current_waypoint_index = 0
        
        self.timer = self.create_timer(
          1.0 / self.control_freq,
          self.control_loop)
        
        self.get_logger().info('Planning and control node initialized')
        self.load_waypoints()
    
    def load_waypoints(self):
        if not self.waypoints_file:
            self.get_logger().warn('Waypoints file not specified')
            return
        
        try:
         self.get_logger().info(f'Loading waypoints from {self.waypoints_file}')
            self.get_logger().info('Waypoints loaded successfully')
     except Exception as e:
            self.get_logger().error(f'Failed to load waypoints: {e}')
    
    def pose_callback(self, msg):
    self.current_pose = msg.pose
    
    def velocity_callback(self, msg):
        self.target_velocity = msg.data
    
    def pure_pursuit_control(self):
        if self.current_pose is None or len(self.waypoints) == 0:
            return None, None
        
        current_x = self.current_pose.position.x
        current_y = self.current_pose.position.y
      
        target_point = None
        min_distance = float('inf')
        
        for i, waypoint in enumerate(self.waypoints):
            distance = math.sqrt(
                (waypoint.position.x - current_x)**2 +
                (waypoint.position.y - current_y)**2
            )
            
            if self.lookahead_distance - 0.5 < distance < self.lookahead_distance + 0.5:
              if distance < min_distance:
              min_distance = distance
                    target_point = waypoint
             self.current_waypoint_index = i
        
    if target_point is None:
         return None, None
        
        dx = target_point.position.x - current_x
        dy = target_point.position.y - current_y
        
        alpha = math.atan2(dy, dx)
        
        steering_angle = math.atan2(2.0 * self.wheelbase * math.sin(alpha), self.lookahead_distance)
        steering_angle = np.clip(steering_angle, -self.max_steering_angle, self.max_steering_angle)
        
        return steering_angle, self.target_velocity
    
    def control_loop(self):
        steering_angle, velocity = self.pure_pursuit_control()
        
        if steering_angle is None:
        return
        
      control_msg = AckermannControlCommand()
        control_msg.header.stamp = self.get_clock().now().to_msg()
        control_msg.header.frame_id = 'base_link'
        control_msg.longitudinal_velocity = velocity
        control_msg.steering_angle = steering_angle
        
        self.control_pub.publish(control_msg)


def main(args=None):
    rclpy.init(args=args)
    node = PlanningControlNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()