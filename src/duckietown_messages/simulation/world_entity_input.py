from typing import Optional

from duckietown_messages.base import BaseMessage
from duckietown_messages.geometry_3d import Transformation, Twist
from duckietown_messages.sensors import Camera, CompressedImage, Imu, Range
from duckietown_messages.standard import Integer

from .camera_exposure import CameraExposure
from .ego_leds import EgoLedProfile
from .sun_direction import SunDirection
from .vehicle_dynamics import VehicleDynamics


class WorldEntityInput(BaseMessage):
    pose: Optional[Transformation] = None
    twist: Optional[Twist] = None
    compressed_image: Optional[CompressedImage] = None
    camera: Optional[Camera] = None
    tof_ranges: Optional[dict[str, Range]] = None
    imus: Optional[dict[str, Imu]] = None
    left_encoder_ticks: Optional[Integer] = None
    right_encoder_ticks: Optional[Integer] = None
    applied_camera_exposure: Optional[CameraExposure] = None  # noqa: UP045
    camera_exposure_error: Optional[str] = None  # noqa: UP045
    applied_sun_direction: Optional[SunDirection] = None  # noqa: UP045
    sun_direction_error: Optional[str] = None  # noqa: UP045
    applied_ego_leds: Optional[EgoLedProfile] = None  # noqa: UP045
    ego_leds_error: Optional[str] = None  # noqa: UP045
    applied_vehicle_dynamics: Optional[VehicleDynamics] = None  # noqa: UP045
    vehicle_dynamics_error: Optional[str] = None  # noqa: UP045
