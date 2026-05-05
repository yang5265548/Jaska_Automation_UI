"""
Preview data used when local UI is running without hardware or simulator inputs.
"""

from robot_types import PerceptionData, SensorData


def preview_sensors() -> SensorData:
    return SensorData(
        motor1_measured_freq=22.0,
        motor3_measured_freq=22.0,
        motor4_measured_freq=21.5,
        motor6_measured_freq=21.5,
        battery1_voltage=24.6,
        battery2_voltage=24.4,
        cam_measured_depth_left=1180.0,
        cam_measured_depth_center=860.0,
        cam_measured_depth_right=1420.0,
        IMU_heading_x=0.4,
        IMU_heading_y=-0.2,
        IMU_heading_z=12.8,
        IO_data_1=1,
        IO_data_2=0,
        IO_data_3=1,
        IO_data_4=0,
        IO_data_5=1,
    )


def preview_perception() -> PerceptionData:
    return PerceptionData(
        obstacle_near=False,
        obstacle_front=False,
        heading=12.8,
        measured_velocity=0.92,
        battery1=24.6,
        battery2=24.4,
        emmergency_stop=False,
        reset_button=False,
    )
