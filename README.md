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

## 1. Publish the image once (teacher)

1. Create a new GitHub repository (e.g. `ros2-lab`) and upload **everything in this folder**, including the hidden `.github/` folder.
2. GitHub builds the image automatically (tab **Actions → Build ROS 2 Lab image**). The first build takes 30–60 min.
   Tick **arm64** in *Run workflow* only if some students use Apple-silicon Macs (much slower build).
3. Open your GitHub profile → **Packages → ros2-lab → Package settings → Change visibility → Public**.
   Students can then download it without logging in.
4. Open `student-kit/.env` and replace `CHANGE-ME` with your GitHub user name in lower case:
   `LAB_IMAGE=ghcr.io/<your-user>/ros2-lab:jazzy`
5. Zip the `student-kit` folder and upload it to the class website (Step 0).

Every new push to `main` rebuilds the image. Students get the update the next time they run `start.bat`.

### Build locally instead (no GitHub)

```bash
docker compose build          # 20–40 min, ~6 GB
docker compose up -d          # then open http://localhost:6080
```
To share without GitHub: `docker save ros2-lab:jazzy | gzip > ros2-lab.tar.gz` and on each PC
`docker load -i ros2-lab.tar.gz`, with `LAB_IMAGE=ros2-lab:jazzy` in `.env`.
Useful in a lab room with slow Internet: copy the file with a USB drive.

## 2. Student requirements

- Windows 10/11 64-bit, **8 GB RAM minimum (16 GB recommended)**, ~15 GB free disk.
- Virtualisation enabled in the BIOS, then **Docker Desktop** with the WSL 2 back-end.
- macOS (Intel or Apple silicon, if you built arm64) and Linux also work with `start.sh`.

## 3. Things to know

- **Graphics are software-rendered** (no GPU in the container). Turtlesim, RViz2 and rqt are smooth.
  Gazebo runs but slower: close other apps and use a smaller `VNC_RESOLUTION` (e.g. `1280x720`) on weak laptops.
- **TurtleBot3 on Jazzy uses `geometry_msgs/msg/TwistStamped` on `/cmd_vel`**, not `Twist`.
  All course code and slides use `TwistStamped`. Old tutorials that publish `Twist` will not move the robot.
- Read laser scans with **`qos_profile_sensor_data`** (best-effort), otherwise no messages arrive.
- Ports are bound to `127.0.0.1`, so the desktop and editor are reachable only from the student's own PC.
  VNC and code-server have no password for that reason — do not change the port mapping to `0.0.0.0`.
- A real TurtleBot3 on the lab network needs host networking and the same `ROS_DOMAIN_ID`.
  That is for later (Nav2 module); Docker Desktop on Windows does not support it well, so use the lab PC for real robots.

## 4. Troubleshooting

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
