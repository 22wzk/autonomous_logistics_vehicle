#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from std_msgs.msg import String
import time


class SystemHealthMonitor(Node):
    def __init__(self):
        super().__init__('system_health_monitor')
        
        self.topics_to_monitor = {
            '/lidar/points': {'type': PointCloud2, 'timeout': 1.0, 'last_time': None},
            '/imu/data': {'type': 'sensor_msgs/msg/Imu', 'timeout': 1.0, 'last_time': None},
            '/localization/pose': {'type': 'geometry_msgs/msg/PoseStamped', 'timeout': 1.0, 'last_time': None},
            '/control/command': {'type': 'autoware_auto_control_msgs/msg/AckermannControlCommand', 'timeout': 0.5, 'last_time': None},
        }
        
        self.subscriptions = {}
        for topic, info in self.topics_to_monitor.items():
        self.subscriptions[topic] = self.create_subscription(
                info['type'],
          topic,
             lambda msg, t=topic: self.topic_callback(t, msg),
                10
            )
        
        self.health_pub = self.create_publisher(String, '/system/health', 10)
        
        self.timer = self.create_timer(1.0, self.check_health)
        
        self.get_logger().info('System health monitor started')
    
    def topic_callback(self, topic_name, msg):
        self.topics_to_monitor[topic_name]['last_time'] = time.time()
    
    def check_health(self):
        current_time = time.time()
        health_status = []
     all_healthy = True
        
     for topic, info in self.topics_to_monitor.items():
            if info['last_time'] is None:
              status = f"❌ {topic}: NOT INITIALIZED"
              all_healthy = False
            elif current_time - info['last_time'] > info['timeout']:
                status = f"⚠️  {topic}: TIMEOUT ({current_time - info['last_time']:.1f}s)"
                all_healthy = False
            else:
      status = f"✓ {topic}: OK"
            
            health_status.append(status)
        
        self.get_logger().info('\n' + '\n'.join(health_status))
        
        health_msg = String()
        health_msg.data = "HEALTHY" if all_healthy else "DEGRADED"
        self.health_pub.publish(health_msg)


def main(args=None):
    rclpy.init(args=args)
    node = SystemHealthMonitor()
    
    try:
   rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
      node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()