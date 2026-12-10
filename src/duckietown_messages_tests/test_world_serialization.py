import pytest
from dtps_http import RawData

from duckietown_messages.actuators import DifferentialPWM
from duckietown_messages.geometry_3d import Position, Quaternion, Transformation
from duckietown_messages.sensors import CompressedImage, Imu, Range
from duckietown_messages.simulation import (
    CameraExposure,
    EgoLedProfile,
    SunDirection,
    WorldEntityInput,
    WorldEntityOutput,
    WorldInput,
    WorldOutput,
)
from duckietown_messages.standard import Boolean, Integer


def test_native_world_input_codec_preserves_sensor_payloads() -> None:
    jpeg = b"\xff\xd8\x00\xff\xd9"
    message = WorldInput(
        session_id=7,
        entities={
            "robot": WorldEntityInput(
                compressed_image=CompressedImage(format="jpeg", data=jpeg),
                tof_ranges={"front": Range(data=None)},
                imus={
                    "body": Imu(
                        orientation_covariance=None,
                        angular_velocity_covariance=None,
                        linear_acceleration_covariance=None,
                    ),
                },
                left_encoder_ticks=Integer(data=0),
            ),
        },
    )
    native = message.to_native()
    entity = native["entities"]["robot"]
    assert "pose" not in entity
    assert entity["compressed_image"]["data"] == jpeg
    assert "data" not in entity["tof_ranges"]["front"]
    assert "angular_velocity" not in entity["imus"]["body"]
    assert entity["left_encoder_ticks"]["data"] == 0

    raw = message.to_rawdata()
    assert raw.get_as_native_object() == native
    decoded = WorldInput.from_rawdata(raw)
    assert isinstance(decoded, WorldInput)
    assert decoded == message
    assert decoded.entities is not None
    ranges = decoded.entities["robot"].tof_ranges
    assert ranges is not None
    assert ranges["front"].data is None


def test_native_world_output_codec_preserves_zero_and_false() -> None:
    message = WorldOutput(
        session_id=7,
        entities={
            "robot": WorldEntityOutput(
                differential_pwm=DifferentialPWM(left=0.0, right=0.2),
                state_reset_flag=Boolean(data=False),
            ),
        },
    )
    native = message.to_native()
    entity = native["entities"]["robot"]
    assert "car_lights" not in entity
    assert entity["differential_pwm"]["left"] == 0.0
    assert entity["state_reset_flag"]["data"] is False
    assert WorldOutput.from_rawdata(message.to_rawdata()) == message


def test_native_world_output_codec_preserves_reset_pose() -> None:
    pose = Transformation(
        position=Position(x=1.25, y=0.0, z=0.4),
        rotation=Quaternion(w=0.0, x=0.0, y=0.0, z=1.0),
    )
    message = WorldOutput(
        session_id=3,
        entities={
            "robot": WorldEntityOutput(
                state_reset_flag=Boolean(data=True),
                state_reset_pose=pose,
            ),
        },
    )
    position = message.to_native()["entities"]["robot"]["state_reset_pose"]["position"]
    assert (position["x"], position["y"], position["z"]) == (1.25, 0.0, 0.4)
    decoded = WorldOutput.from_rawdata(message.to_rawdata())
    assert decoded == message
    assert decoded.entities is not None
    assert decoded.entities["robot"].state_reset_pose == pose
    # a reset without a pose stays as it was
    plain = WorldOutput(entities={"robot": WorldEntityOutput(state_reset_flag=Boolean(data=True))})
    assert "state_reset_pose" not in plain.to_native()["entities"]["robot"]
    assert WorldOutput.from_rawdata(plain.to_rawdata()) == plain


def test_native_world_codec_supports_empty_aggregates_and_resets() -> None:
    reset = RawData.cbor_from_native_object(None)
    for message_cls in (WorldInput, WorldOutput):
        message = message_cls(entities={})
        assert message.to_native()["entities"] == {}
        assert "session_id" not in message.to_native()
        assert message_cls.from_rawdata(message.to_rawdata()) == message
        assert message_cls.from_rawdata(reset, allow_none=True) is None
    ordinary_message = Boolean(data=False)
    assert ordinary_message.to_native() == ordinary_message.model_dump()
    assert (
        ordinary_message.to_rawdata().get_as_native_object()
        == ordinary_message.model_dump()
    )


def test_native_camera_exposure_preserves_explicit_zero() -> None:
    exposure = CameraExposure(sensor="front_center", offset_ev=0)
    command = WorldOutput(entities={
        "reset": WorldEntityOutput(
            state_reset_flag=Boolean(data=True),
            state_reset_camera_exposure=exposure,
        ),
        "step": WorldEntityOutput(),
    })
    assert WorldOutput.from_rawdata(command.to_rawdata()) == command
    assert command.to_native()["entities"]["reset"]["state_reset_camera_exposure"] == {
        "sensor": "front_center", "offset_ev": 0.0,
    }
    assert "state_reset_camera_exposure" not in command.to_native()["entities"]["step"]
    result = WorldInput(entities={
        "reset": WorldEntityInput(applied_camera_exposure=exposure),
        "failed": WorldEntityInput(camera_exposure_error="missing Renderer confirmation"),
    })
    assert WorldInput.from_rawdata(result.to_rawdata()) == result


@pytest.mark.parametrize("offset", [-4.001, 4.001, float("nan"), float("inf")])
def test_camera_exposure_refuses_offsets_outside_supported_range(offset: float) -> None:
    with pytest.raises(ValueError, match="offset_ev"):
        CameraExposure(sensor="front_center", offset_ev=offset)


def test_native_sun_direction_distinguishes_zero_angles_from_nominal() -> None:
    sun = SunDirection(azimuth_deg=0, elevation_deg=0)
    command = WorldOutput(entities={
        "profile": WorldEntityOutput(
            state_reset_flag=Boolean(data=True), state_reset_sun_direction=sun,
        ),
        "nominal": WorldEntityOutput(state_reset_flag=Boolean(data=True)),
    })
    native = command.to_native()["entities"]
    assert native["profile"]["state_reset_sun_direction"] == sun.model_dump()
    assert "state_reset_sun_direction" not in native["nominal"]
    assert WorldOutput.from_rawdata(command.to_rawdata()) == command
    result = WorldInput(entities={"profile": WorldEntityInput(applied_sun_direction=sun)})
    assert WorldInput.from_rawdata(result.to_rawdata()) == result


@pytest.mark.parametrize(("azimuth", "elevation"), [
    (-0.01, 30), (361, 30), (90, -1), (0, 91), (float("nan"), 45), (0, float("inf")),
])
def test_sun_direction_requires_finite_bounded_angles(azimuth: float, elevation: float) -> None:
    with pytest.raises(ValueError):
        SunDirection(azimuth_deg=azimuth, elevation_deg=elevation)


def test_native_ego_leds_distinguish_off_from_an_unprofiled_reset() -> None:
    off = EgoLedProfile(front_intensity_scale=0, rear_intensity_scale=0, range_scale=1)
    reset = Boolean(data=True)
    command = WorldOutput(entities={
        "off": WorldEntityOutput(state_reset_flag=reset, state_reset_ego_leds=off),
        "nominal": WorldEntityOutput(state_reset_flag=reset),
    })
    native = command.to_native()
    assert native["entities"]["off"]["state_reset_ego_leds"] == off.model_dump()
    assert "state_reset_ego_leds" not in native["entities"]["nominal"]
    assert WorldOutput.model_validate(native).entities["off"].state_reset_ego_leds == off


@pytest.mark.parametrize("scale", [-0.01, 1.01, float("inf"), float("nan"), True])
def test_ego_led_profile_rejects_an_invalid_scale(scale: float) -> None:
    with pytest.raises(ValueError):
        EgoLedProfile(front_intensity_scale=scale, rear_intensity_scale=1, range_scale=1)
