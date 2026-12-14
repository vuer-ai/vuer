# /// script
# requires-python = ">=3.10"
# dependencies = ["vuer==0.2.0", "numpy", "websockets>=14"]
# ///
"""View a vuer-unity point cloud and hand joints over a trusted LAN.

Run with the IP and optional code shown in the headset, then open the viewer.
    uv run live_view.py 192.168.1.23 --code 123456
    https://vuer.ai?ws=ws://localhost:8012

For trusted local tests only, receive events from a publisher on this computer.
    uv run live_view.py --listen

The test receiver starts when the viewer opens. It accepts binary Vuer events
with position-mode hands on loopback without authentication. Both modes use ws://.
"""

import argparse
from urllib.parse import urlencode

import numpy as np
from vuer import Vuer, VuerSession
from vuer.protocol import pack_event, unpack_event
from vuer.schemas import PointCloud
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve


async def display(socket, session: VuerSession):
    async for raw in socket:
        event = unpack_event(raw)
        kind, value = event["etype"], event["value"]
        if kind == "POINT_CLOUD":
            points = np.asarray(value["vertices"], np.float32).reshape(-1, 3)
            height = np.clip((points[:, 1] + 0.5) / 2.5, 0, 1)
            colors = np.column_stack((height, np.full_like(height, 0.6), 1 - height))
            session.upsert @ PointCloud(key="cloud", vertices=points, colors=colors, size=0.01)
        elif kind == "HAND_MOVE":
            # Position mode supplies xyz triples. Clear the joints if tracking stops.
            hands = [np.asarray(value.get(side, []), np.float32).reshape(-1, 3) for side in ("left", "right")]
            joints = np.concatenate(hands)
            joints = joints[np.isfinite(joints).all(axis=1)]  # Untracked joints are NaN.
            colors = np.tile([255, 76, 25], (len(joints), 1)).astype(np.uint8)
            session.upsert @ PointCloud(key="hands", vertices=joints, colors=colors, size=0.02)
        elif kind == "ERROR":
            print("Headset error:", value)


async def stream(session: VuerSession, args):
    if args.listen:
        async with serve(lambda ws: display(ws, session), args.listen, args.port, max_size=2**26) as server:
            print(f"Waiting for a publisher on ws://{args.listen}:{args.port}")
            await server.serve_forever()
        return

    query = "?" + urlencode({"code": args.code}) if args.code else ""
    async with connect(f"ws://{args.ip}:{args.port}/{query}", max_size=2**26, compression=None) as socket:
        topics = {
            "hands": {"pose": "position", "fps": args.hand_fps},
            "pointcloud": {"stride": 3, "fps": args.cloud_fps},
        }
        for key, value in topics.items():
            await socket.send(pack_event({"etype": "SUBSCRIBE", "key": key, "value": value}))
        await display(socket, session)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("ip", nargs="?", help="headset IP address")
    mode.add_argument("--listen", nargs="?", const="127.0.0.1", choices=["127.0.0.1"], help="trusted local tests only")
    parser.add_argument("--port", type=int, default=8765, help="sensor WebSocket port (default 8765)")
    parser.add_argument("--code", help="headset session code")
    parser.add_argument("--hand-fps", type=float, default=30, help="requested hand rate (default 30)")
    parser.add_argument("--cloud-fps", type=float, default=5, help="requested point cloud rate (default 5)")
    args = parser.parse_args()
    if args.listen and args.code:
        parser.error("--code is only for connecting to a headset")

    app = Vuer(host="127.0.0.1")
    print("Open https://vuer.ai?ws=ws://localhost:8012")

    @app.spawn(start=True)
    async def live_view(session: VuerSession):
        await stream(session, args)


if __name__ == "__main__":
    main()
