FROM ros:jazzy-ros-base-noble

SHELL ["/bin/bash", "-o", "pipefail", "-c"]
WORKDIR /opt/m3pro_ws

COPY src/ src/
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        libegl-mesa0 \
        libgl1-mesa-dri \
        python3-colcon-common-extensions \
    && rosdep update --rosdistro jazzy \
    && DEBIAN_FRONTEND=noninteractive rosdep install \
        --from-paths src --ignore-src --rosdistro jazzy -y \
    && source /opt/ros/jazzy/setup.bash \
    && colcon build --base-paths src --merge-install \
        --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3 \
    && rm -rf build log /var/lib/apt/lists/*

COPY LICENSE /usr/share/doc/m3pro/LICENSE
COPY --chmod=755 docker/entrypoint.sh /usr/local/bin/m3pro-entrypoint

ENV LIBGL_ALWAYS_SOFTWARE=1
ENTRYPOINT ["/usr/local/bin/m3pro-entrypoint"]
CMD ["ros2", "launch", "m3pro_bringup", "bringup.launch.py", "gui:=false", "rviz:=false"]
