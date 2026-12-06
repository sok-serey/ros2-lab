# ROS 2 Lab — Docker desktop for the IT & Robotics Lab

Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic · TurtleBot3 · RViz2 · rqt · Nav2 · SLAM Toolbox
A full XFCE Linux desktop that runs in the browser, plus VS Code in the browser.
Students no longer need to dual-boot.

| What | Where |
|---|---|
| Linux desktop (noVNC) | http://localhost:6080 |
| VS Code (code-server) | http://localhost:8080 |
| Student workspace | `~/ros2_ws` (Docker volume, kept between restarts) |
| Course examples | `~/course_examples` (fresh copy on every start) |
| File exchange with Windows | `shared/` folder next to `start.bat` = `~/shared` in the lab |

## 1. Student requirements

- Windows 10/11 64-bit, **8 GB RAM minimum (16 GB recommended)**, ~15 GB free disk.
- Virtualisation enabled in the BIOS, then **Docker Desktop** with the WSL 2 back-end.
- macOS (Intel or Apple silicon, if you built arm64) and Linux also work with `start.sh`.

## 2. Things to know

- **Graphics are software-rendered** (no GPU in the container). Turtlesim, RViz2 and rqt are smooth.
  Gazebo runs but slower: close other apps and use a smaller `VNC_RESOLUTION` (e.g. `1280x720`) on weak laptops.
- **TurtleBot3 on Jazzy uses `geometry_msgs/msg/TwistStamped` on `/cmd_vel`**, not `Twist`.
  All course code and slides use `TwistStamped`. Old tutorials that publish `Twist` will not move the robot.
- Read laser scans with **`qos_profile_sensor_data`** (best-effort), otherwise no messages arrive.
- Ports are bound to `127.0.0.1`, so the desktop and editor are reachable only from the student's own PC.
  VNC and code-server have no password for that reason — do not change the port mapping to `0.0.0.0`.
- A real TurtleBot3 on the lab network needs host networking and the same `ROS_DOMAIN_ID`.
  That is for later (Nav2 module); Docker Desktop on Windows does not support it well, so use the lab PC for real robots.

## 3. Troubleshooting

| Problem | Fix |
|---|---|
| `start.bat` says Docker is not running | Open Docker Desktop, wait for *Engine running*. |
| Black screen in the browser | Wait 20 s and reload. Still black: `docker compose restart`. |
| Gazebo window is grey / very slow | First start compiles shaders (1–2 min). Use 1280x720. Close Chrome tabs. |
| Robot does not move | Check `ros2 topic info /cmd_vel` → must be `TwistStamped`. |
| `ros2: command not found` | Open a new terminal (the `.bashrc` sources ROS). |
| Start from zero (deletes the student's code!) | `docker compose down -v` |
| See logs | `docker logs ros2-lab` and `/var/log/supervisor/*.log` inside |

Run **Lab check** on the desktop (or `lab-check` in a terminal) to verify the installation.
