from pydantic import BaseModel, ConfigDict, Field


class EgoLedProfile(BaseModel):
    """Scale the authored headlamps and rear lamps in one Gym episode."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    front_intensity_scale: float = Field(strict=True, ge=0, le=1, allow_inf_nan=False)
    rear_intensity_scale: float = Field(strict=True, ge=0, le=1, allow_inf_nan=False)
    range_scale: float = Field(strict=True, ge=0, le=1, allow_inf_nan=False)
