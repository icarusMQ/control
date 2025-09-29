from __future__ import annotations

from dataclasses import dataclass

def float_to_int8(value: float) -> int:
    """Map -1.0..1.0 to signed 8-bit range -127..127 (avoid -128)."""
    v = max(-1.0, min(1.0, value))
    scaled = int(round(v * 127.0))
    if scaled < -127:
        scaled = -127
    if scaled > 127:
        scaled = 127
    return scaled

@dataclass
class ControlValues:
    left: float
    right: float

    def clamp(self) -> "ControlValues":
        return ControlValues(
            max(-1.0, min(1.0, self.left)),
            max(-1.0, min(1.0, self.right)),
        )

    def to_csv(self) -> bytes:
        c = self.clamp()
        return f"{c.left:.3f},{c.right:.3f}".encode()

    def to_binary(self, checksum: bool = False) -> bytes:
        c = self.clamp()
        b_left = float_to_int8(c.left) & 0xFF
        b_right = float_to_int8(c.right) & 0xFF
        if checksum:
            chk = (b_left ^ b_right) & 0xFF
            return bytes([b_left, b_right, chk])
        return bytes([b_left, b_right])
