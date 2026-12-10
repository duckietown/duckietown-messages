from pydantic import BaseModel, ConfigDict, Field


class SunDirection(BaseModel):
    """Direction toward the sun: azimuth from map +Y toward +X, in degrees."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    azimuth_deg: float = Field(strict=True, ge=0, le=360, allow_inf_nan=False)
    elevation_deg: float = Field(strict=True, ge=0, le=90, allow_inf_nan=False)
