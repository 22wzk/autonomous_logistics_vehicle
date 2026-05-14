# 自定义雷达目标消息
std_msgs/Header header

uint32 track_id
geometry_msgs/Point position  # 相对雷达坐标系 (x, y, z)
geometry_msgs/Vector3 velocity  # 相对速度 (vx, vy, vz)
float32 rcs  # 雷达散射截面积
float32 snr  # 信噪比
uint8 status  # 0=invalid, 1=new, 2=tracked, 3=lost