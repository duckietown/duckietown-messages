from pydantic import BaseModel, ConfigDict, Field

MAX_CAMERA_EXPOSURE_EV = 4.0


class CameraExposure(BaseModel):
    """An exposure offset in stops for a named camera of one entity."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sensor: str = Field(strict=True, min_length=1)
    offset_ev: float = Field(
        strict=True, ge=-MAX_CAMERA_EXPOSURE_EV, le=MAX_CAMERA_EXPOSURE_EV,
        allow_inf_nan=False,
    )
