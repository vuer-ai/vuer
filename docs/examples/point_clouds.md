# Point Clouds

This section covers displaying point cloud data in Vuer, including loading from files and programmatic streaming.

## Show Point Clouds Programmatically and Fast
Learn **two methods** for displaying point clouds: loading PLY files from a static server or sending vertices/colors directly via websocket.

**[View full example →](point_clouds/pointcloud.md)**

<img src="figures/pointcloud.png" width="80%">

## Live point cloud and hands from Quest 3

Start [vuer-unity](https://vuer-unity.vuer.ai/) on your headset.
On a computer on the same trusted network, {download}`download live_view.py <point_clouds/live_view.py>`.
Run it with the IP address and code shown in the headset.

```bash
uv run live_view.py 192.168.1.23 --code 123456
```

Open [the Vuer viewer](https://vuer.ai?ws=ws://localhost:8012) to start streaming.
The room is colored by height and your hand joints appear in orange.
The stream is unencrypted. Omit `--code` only when the headset is in open mode.

## PointCloud Animation
Animate point clouds using `TimelineControls` and the global `app.update` method to broadcast updates to all connected clients.

**[View full example →](point_clouds/animation.md)**

## PointCloud Animation (Upsert)
Similar to the animation example above, but uses session-based `proxy.upsert` to target specific client sessions instead of global broadcasting.

**[View full example →](point_clouds/animation_upsert.md)**

## Depth Point Cloud
Generate point clouds directly from depth images using the `DepthPointCloud` component with colormap support.

**[View full example →](point_clouds/depth_pointcloud.md)**

## Example List

```{eval-rst}
.. toctree::
    :maxdepth: 1

    Programmatic PointCloud <point_clouds/pointcloud.md>
    PointCloud Animation <point_clouds/animation.md>
    PointCloud Animation (Upsert) <point_clouds/animation_upsert.md>
    Depth Point Cloud <point_clouds/depth_pointcloud.md>
```
