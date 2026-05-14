#!/usr/bin/env python3

import csv
import yaml
import numpy as np
from pathlib import Path

class WaypointGenerator:
    def __init__(self):
        self.waypoints = []
    
    def add_waypoint(self, x, y, velocity=2.0):
        self.waypoints.append({
            'x': x,
            'y': y,
        'velocity': velocity
        })
    
    def generate_straight_line(self, start_x, start_y, end_x, end_y, 
                         num_points=50, velocity=2.0):
        x_points = np.linspace(start_x, end_x, num_points)
        y_points = np.linspace(start_y, end_y, num_points)
        
        for x, y in zip(x_points, y_points):
            self.add_waypoint(x, y, velocity)
    
    def generate_curve(self, center_x, center_y, radius, 
                    start_angle, end_angle, num_points=30, velocity=1.5):
        angles = np.linspace(start_angle, end_angle, num_points)
        
        for angle in angles:
            x = center_x + radius * np.cos(angle)
            y = center_y + radius * np.sin(angle)
            self.add_waypoint(x, y, velocity)
    
  def save_to_csv(self, filename):
        with open(filename, 'w', newline='') as f:
          writer = csv.writer(f)
            writer.writerow(['x', 'y', 'velocity'])
            for wp in self.waypoints:
                writer.writerow([wp['x'], wp['y'], wp['velocity']])
        print(f'Waypoints saved to {filename}')
    
    def save_to_yaml(self, filename):
        data = {'waypoints': self.waypoints}
      with open(filename, 'w') as f:
            yaml.dump(data, f, default_flow_style=False)
        print(f'Waypoints saved to {filename}')
    
    def load_from_csv(self, filename):
        self.waypoints = []
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
         for row in reader:
           self.waypoints.append({
               'x': float(row['x']),
                    'y': float(row['y']),
                 'velocity': float(row['velocity'])
                })
     print(f'Loaded {len(self.waypoints)} waypoints from {filename}')


def generate_factory_route():
    generator = WaypointGenerator()
    
    print("Generating factory route waypoints...")
    
    generator.generate_straight_line(0, 0, 50, 0, num_points=50, velocity=2.0)
    
    generator.generate_curve(50, 10, 10, -np.pi/2, 0, num_points=20, velocity=1.5)
    
    generator.generate_straight_line(60, 10, 60, 50, num_points=40, velocity=2.0)
    
    generator.generate_curve(50, 50, 10, 0, np.pi/2, num_points=20, velocity=1.5)
    
    generator.generate_straight_line(50, 60, 0, 60, num_points=50, velocity=2.0)
    
    output_dir = Path(__file__).parent.parent / 'config'
    output_dir.mkdir(exist_ok=True)
    
    generator.save_to_csv(output_dir / 'waypoints.csv')
    generator.save_to_yaml(output_dir / 'waypoints.yaml')
    
    print(f"Total waypoints: {len(generator.waypoints)}")
    print("Route generation complete!")


if __name__ == '__main__':
    generate_factory_route()