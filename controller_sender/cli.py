from __future__ import annotations

import argparse
import socket
import time
from typing import Optional

from .controller import XboxControllerReader, AxisConfig
from .packets import ControlValues

DEFAULT_RATE_HZ = 30


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Xbox controller -> UDP left/right wheel sender")
    p.add_argument("--ip", required=True, help="ESP32 target IP address")
    p.add_argument("--port", type=int, default=4210, help="UDP port (default 4210)")
    p.add_argument("--format", choices=["csv", "bin", "bin+chk"], default="csv", help="Packet format")
    p.add_argument("--rate", type=int, default=DEFAULT_RATE_HZ, help="Send rate Hz (default 30)")
    p.add_argument("--deadzone", type=float, default=0.08, help="Analog deadzone (default 0.08)")
    p.add_argument("--invert-left", action="store_true", help="Invert left stick Y")
    p.add_argument("--invert-right", action="store_true", help="Invert right stick Y")
    p.add_argument("--smooth", type=float, default=0.25, help="Smoothing alpha 0..1 (0 disables)")
    p.add_argument("--idle-heartbeat", action="store_true", help="Send zero packet when idle (else send only on change)")
    p.add_argument("--change-threshold", type=float, default=0.01, help="Min change to trigger send in event mode")
    p.add_argument("--timeout-exit", type=float, default=0.0, help="Exit if no controller for N seconds (0 disables)")
    return p


def format_packet(vals: ControlValues, fmt: str):
    if fmt == "csv":
        return vals.to_csv()
    elif fmt == "bin":
        return vals.to_binary(False)
    elif fmt == "bin+chk":
        return vals.to_binary(True)
    else:
        raise ValueError("unknown format")


def run(args):
    cfg = AxisConfig(
        deadzone=args.deadzone,
        invert_left=args.invert_left,
        invert_right=args.invert_right,
        smooth_alpha=args.smooth,
    )
    controller = XboxControllerReader(cfg)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    target = (args.ip, args.port)

    period = 1.0 / max(1, args.rate)
    last_send_time = 0.0
    last_vals = ControlValues(0.0, 0.0)

    print(f"Starting send loop to {target} format={args.format} rate={args.rate}Hz")
    try:
        while True:
            now = time.time()
            if now - last_send_time < period:
                time.sleep(0.001)
                continue
            left, right = controller.read_axes()
            vals = ControlValues(left, right)
            changed = (abs(vals.left - last_vals.left) >= args.change_threshold or
                       abs(vals.right - last_vals.right) >= args.change_threshold)
            if args.idle-heartbeat or changed:
                pkt = format_packet(vals, args.format)
                sock.sendto(pkt, target)
                last_send_time = now
                last_vals = vals
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        controller.close()


def main():
    parser = build_arg_parser()
    args = parser.parse_args()
    run(args)

if __name__ == "__main__":
    main()
