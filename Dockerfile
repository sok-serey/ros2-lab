# ROS 2 Lab desktop — Ubuntu 24.04 + ROS 2 Jazzy + Gazebo Harmonic
# A full Linux desktop (XFCE) in your web browser, for the IT & Robotics Lab.
#
#   Desktop : http://localhost:6080   (noVNC)
#   Editor  : http://localhost:8080   (VS Code in the browser)
#
# Build:  docker build -t ros2-lab .
FROM ros:jazzy-ros-base

ARG DEBIAN_FRONTEND=noninteractive
ARG USERNAME=student
ARG CODE_SERVER_VERSION=4.96.4

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=Asia/Phnom_Penh \
    ROS_DISTRO=jazzy \
    TURTLEBOT3_MODEL=burger \
    VNC_RESOLUTION=1600x900 \
    LIBGL_ALWAYS_SOFTWARE=1 \
    QT_X11_NO_MITSHM=1

# ---------------------------------------------------------------- desktop ---
RUN apt-get update && apt-get install -y --no-install-recommends \
      xfce4 xfce4-terminal xfce4-taskmanager mousepad ristretto thunar \
      dbus-x11 x11-xserver-utils xauth \
      tigervnc-standalone-server tigervnc-tools \
      novnc websockify \
      supervisor sudo \
      fonts-dejavu fonts-noto-color-emoji \
      mesa-utils libgl1-mesa-dri \
      curl wget ca-certificates git nano vim less tree htop zip unzip \
      iputils-ping net-tools bash-completion \
      python3-pip python3-colcon-common-extensions python3-argcomplete \
    && apt-get purge -y xfce4-screensaver xscreensaver light-locker || true \
    && rm -rf /var/lib/apt/lists/*

# ----------------------------------------------------------- ROS 2 + sim ---
RUN apt-get update && apt-get install -y --no-install-recommends \
      ros-jazzy-desktop \
      ros-jazzy-ros-gz \
      ros-jazzy-turtlesim \
      ros-jazzy-rqt ros-jazzy-rqt-common-plugins ros-jazzy-rqt-tf-tree \
      ros-jazzy-tf2-tools ros-jazzy-tf-transformations \
      ros-jazzy-xacro ros-jazzy-joint-state-publisher-gui \
      ros-jazzy-teleop-twist-keyboard \
      ros-jazzy-turtlebot3 \
      ros-jazzy-turtlebot3-msgs \
      ros-jazzy-turtlebot3-simulations \
      ros-jazzy-navigation2 ros-jazzy-nav2-bringup \
      ros-jazzy-slam-toolbox \
      python3-transforms3d \
    && rm -rf /var/lib/apt/lists/*

# --------------------------------------------- VS Code in the browser -------
RUN curl -fsSL https://code-server.dev/install.sh \
      | sh -s -- --method=standalone --prefix=/opt/code-server --version=${CODE_SERVER_VERSION} \
    && ln -s /opt/code-server/bin/code-server /usr/local/bin/code-server

# ------------------------------------------------------------- the user -----
# Ubuntu 24.04 images ship a default "ubuntu" user (uid 1000); replace it.
RUN (userdel -r ubuntu 2>/dev/null || true) \
    && useradd -m -s /bin/bash -u 1000 ${USERNAME} \
    && echo "${USERNAME} ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME}

# Course examples (read-only reference copy) and lab files
COPY course_examples /opt/course/examples
COPY rootfs/ /

# Files edited on Windows may have CRLF line endings, which break shell scripts in Linux
RUN find /usr/local/bin /etc/ros2-lab /etc/supervisor/conf.d /usr/share/novnc/index.html /opt/course/examples \
      -type f -exec sed -i 's/\r$//' {} + \
    && chmod +x /usr/local/bin/*
RUN sudo -H -u ${USERNAME} code-server --install-extension ms-python.python || true
RUN sudo -H -u ${USERNAME} rosdep update --rosdistro jazzy || true

# The workspace lives in a Docker volume so it survives restarts
VOLUME ["/home/student/ros2_ws"]

EXPOSE 6080 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s \
  CMD curl -fs http://localhost:6080/vnc.html >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/lab-entrypoint"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
