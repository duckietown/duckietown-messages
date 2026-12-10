from pydantic import BaseModel, ConfigDict, Field


class VehicleDynamics(BaseModel):
    """Concrete DB21 motor inputs for one Gym episode."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    motor_constant_left: float = Field(gt=0, allow_inf_nan=False)
    motor_constant_right: float = Field(gt=0, allow_inf_nan=False)
    trim: float = Field(gt=-1, lt=1, allow_inf_nan=False)
    command_delay_s: float = Field(ge=0, le=1, allow_inf_nan=False)
    pwm_deadband_left: float = Field(default=0, ge=0, lt=1)
    pwm_deadband_right: float = Field(default=0, ge=0, lt=1)
