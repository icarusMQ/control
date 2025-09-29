from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Tuple, Optional

import pygame

@dataclass
class AxisConfig:
    deadzone: float = 0.08
    invert_left: bool = False
    invert_right: bool = False
    smooth_alpha: float = 0.25  # 0 disables smoothing

class XboxControllerReader:
    def __init__(self, axis_cfg: AxisConfig):
        self.axis_cfg = axis_cfg
        pygame.init()
        pygame.joystick.init()
        if pygame.joystick.get_count() == 0:
            raise RuntimeError("No joystick detected. Make sure the Xbox controller is paired and connected.")
        self.joy = pygame.joystick.Joystick(0)
        self.joy.init()
        self._smooth_left = 0.0
        self._smooth_right = 0.0

    def _apply_deadzone(self, v: float) -> float:
        dz = self.axis_cfg.deadzone
        if abs(v) < dz:
            return 0.0
        # Optional: rescale outside deadzone
        return (abs(v) - dz) / (1 - dz) * (1 if v > 0 else -1)

    def _smooth(self, prev: float, current: float) -> float:
        a = self.axis_cfg.smooth_alpha
        if a <= 0:
            return current
        return prev + a * (current - prev)

    def read_axes(self) -> Tuple[float, float]:
        # Pump events so pygame updates internal state
        pygame.event.pump()
        # Axis mapping (common for Xbox on Windows with pygame):
        # 0 = left X, 1 = left Y, 2 = right X, 3 = right Y OR sometimes 4 = right Y
        # We'll read by name if possible; fallback to indices
        try:
            left_y = self.joy.get_axis(1)
            right_y = self.joy.get_axis(4) if self.joy.get_numaxes() > 4 else self.joy.get_axis(3)
        except Exception:
            left_y = 0.0
            right_y = 0.0

        # Invert because many controllers report up as negative
        left = -left_y
        right = -right_y

        if self.axis_cfg.invert_left:
            left = -left
        if self.axis_cfg.invert_right:
            right = -right

        left = self._apply_deadzone(left)
        right = self._apply_deadzone(right)

        left = self._smooth(self._smooth_left, left)
        right = self._smooth(self._smooth_right, right)
        self._smooth_left = left
        self._smooth_right = right
        return (max(-1.0, min(1.0, left)), max(-1.0, min(1.0, right)))

    def close(self):
        try:
            self.joy.quit()
        except Exception:
            pass
        pygame.quit()
