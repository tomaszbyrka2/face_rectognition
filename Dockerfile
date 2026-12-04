# Base image for ROS 2 Jazzy on Ubuntu 24.04 (Noble)
FROM ros:jazzy-ros-core-noble

# Install bootstrap tools
RUN apt-get update && apt-get install --no-install-recommends -y \
    build-essential \
    git \
    python3-colcon-common-extensions \
    python3-colcon-mixin \
    python3-rosdep \
    python3-vcstool \
    python3-pip \
    ros-jazzy-ros-base=0.11.0-1* \
    python3-numpy \
    python3-setuptools \
	libopencv-dev python3-opencv \
    && pip3 uninstall -y --break-system-packages numpy || true \
    && rm -rf /var/lib/apt/lists/*

# Bootstrap rosdep
RUN rosdep init && \
    rosdep update --rosdistro $ROS_DISTRO

# Setup colcon mixin and metadata
RUN colcon mixin add default \
      https://raw.githubusercontent.com/colcon/colcon-mixin-repository/master/index.yaml && \
    colcon mixin update && \
    colcon metadata add default \
      https://raw.githubusercontent.com/colcon/colcon-metadata-repository/master/index.yaml && \
    colcon metadata update

# Set up workspace and copy your ROS 2 packages (adjust ./src path if needed)
WORKDIR /ros2_ws
COPY ./src /ros2_ws/src

# Install package dependencies via rosdep
RUN apt-get update && \
    rosdep install --from-paths src --ignore-src -r -y && \
    rm -rf /var/lib/apt/lists/*

# Source ROS 2 Jazzy and build the workspace in a single shell
RUN . /opt/ros/jazzy/setup.sh && \
    colcon build --symlink-install

# Automatically source ROS 2 and the workspace whenever the container starts
RUN echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc && \
    echo "source /ros2_ws/install/setup.bash" >> ~/.bashrc

CMD ["bash", "-c", "source /opt/ros/jazzy/setup.bash && source /ros2_ws/install/setup.bash && ros2 launch face_sim sim.launch.py"]
