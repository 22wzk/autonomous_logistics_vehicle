#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
import sensor_msgs_py.point_cloud2 as pc2
import numpy as np
import open3d as o3d
from pathlib import Path


class MapProcessor:
    def __init__(self):
        self.pcd = None
    
    def load_pcd(self, filename):
        print(f"Loading point cloud from {filename}...")
        self.pcd = o3d.io.read_point_cloud(filename)
        print(f"Loaded {len(self.pcd.points)} points")
        return self.pcd
    
    def downsample(self, voxel_size=0.1):
        print(f"Downsampling with voxel size {voxel_size}m...")
        self.pcd = self.pcd.voxel_down_sample(voxel_size)
        print(f"After downsampling: {len(self.pcd.points)} points")
        return self.pcd
    
    def remove_outliers(self, nb_neighbors=20, std_ratio=2.0):
        print("Removing outliers...")
        self.pcd, ind = self.pcd.remove_statistical_outlier(
            nb_neighbors=nb_neighbors,
            std_ratio=std_ratio
        )
        print(f"After outlier removal: {len(self.pcd.points)} points")
        return self.pcd
    
    def crop_region(self, min_bound, max_bound):
        print(f"Cropping region: {min_bound} to {max_bound}")
        bbox = o3d.geometry.AxisAlignedBoundingBox(
       min_bound=min_bound,
            max_bound=max_bound
        )
        self.pcd = self.pcd.crop(bbox)
        print(f"After cropping: {len(self.pcd.points)} points")
        return self.pcd
    
    def save_pcd(self, filename):
        print(f"Saving point cloud to {filename}...")
        o3d.io.write_point_cloud(filename, self.pcd)
        print("Saved successfully")
    
    def visualize(self):
        print("Visualizing point cloud...")
        o3d.visualization.draw_geometries([self.pcd])


def process_factory_map(input_file, output_file):
    processor = MapProcessor()
    
    processor.load_pcd(input_file)
    
    processor.downsample(voxel_size=0.1)
    
    processor.remove_outliers(nb_neighbors=20, std_ratio=2.0)
    
    min_bound = np.array([-50, -50, -2])
    max_bound = np.array([100, 100, 5])
    processor.crop_region(min_bound, max_bound)
    
    processor.save_pcd(output_file)
    
    processor.visualize()
    
    print("Map processing complete!")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python map_processor.py <input.pcd> <output.pcd>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    process_factory_map(input_file, output_file)