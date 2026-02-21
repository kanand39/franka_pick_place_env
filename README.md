# Franka Pick & Place Environment (ROS2 + Gazebo)

This repository provides a ROS2 + Gazebo simulation environment for a 6-DOF Franka arm performing a pick-and-place task.

The environment exposes a **discrete action space** and satisfies the following constraints:

## Action Space

* `MoveTo`   → `/move_to_goal`
* `Detect`   → `/detect`
* `Align`    → `/align`
* `PickUp`   → `/pick_up`
* `Drop`     → `/drop`

## Environment Constraints

* The goal (green box) position is always known.
* The object (green ball) position is initially unknown.
* The object must be detected before alignment or pickup.
* A wrist-mounted camera is attached to the robot.
* The action space is exposed via ROS2 services.

---

# System Requirements

* Ubuntu 22.04
* ROS2 Humble
* Gazebo Classic
* Python 3.10+

---

# 1. Install ROS2 Humble

Follow official instructions:

https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html

After installation:

```bash
source /opt/ros/humble/setup.bash
````

Add to `.bashrc`:

```bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
```

---

# 2. Install Dependencies

Install Gazebo + ROS integration and tools:

```bash
sudo apt install \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-rqt-image-view \
  ros-humble-xacro \
  ros-humble-robot-state-publisher \
  ros-humble-franka-description
```

This package uses the official `franka_description` URDF and spawns the robot into Gazebo from the Xacro file:
`urdf/panda_with_wrist_camera.urdf.xacro`.

You do **not** need to edit `~/.gazebo/models` or `model://franka_panda`.

---

# 3. Create ROS2 Workspace

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
```

Clone this repository:

```bash
git clone <YOUR_REPO_URL> franka_pick_place_env
```

---

# 4. Build the Package

```bash
cd ~/ros2_ws
colcon build --packages-select franka_pick_place_env
source install/setup.bash
```

Add to `.bashrc`:

```bash
echo "source ~/ros2_ws/install/setup.bash" >> ~/.bashrc
```

---

# 5. Launch the Environment

```bash
ros2 launch franka_pick_place_env franka_env.launch.py
```

This will:

* Launch Gazebo with `franka_world.sdf`
* Spawn:

  * Franka robot (from `panda_with_wrist_camera.urdf.xacro`)
  * Green goal box
  * Green balls
* Start the high-level controller node

---

# 6. What You Should See

In Gazebo:

* Franka arm at origin
* Green rectangular goal box
* Cluster of green spheres (balls)
* Wrist camera mounted on the end effector (publishing images)

---

# 7. View Wrist Camera

List topics:

```bash
ros2 topic list | grep wrist
```

Expected:

```text
/franka/wrist_camera/image_raw
```

Open viewer:

```bash
ros2 run rqt_image_view rqt_image_view
```

Select:

```text
/franka/wrist_camera/image_raw
```

---

# 8. Run Action Space Commands

Open a new terminal and source workspace:

```bash
source ~/ros2_ws/install/setup.bash
```

## Detect

```bash
ros2 service call /detect std_srvs/srv/Trigger {}
```

## Align

```bash
ros2 service call /align std_srvs/srv/Trigger {}
```

## Pick Up

```bash
ros2 service call /pick_up std_srvs/srv/Trigger {}
```

## Move To Goal

```bash
ros2 service call /move_to_goal std_srvs/srv/Trigger {}
```

## Drop

```bash
ros2 service call /drop std_srvs/srv/Trigger {}
```

---

# Expected Console Output Example

```text
Detect: scanning with wrist camera for green ball.
Detect: ball pose now known to env at (0.500, 0.300, 0.450).
Align: aligning EE over ball.
PickUp: moving down and grasping ball.
MoveTo: moving to known goal pose.
Drop: releasing ball.
```

---

# Action Logic

* Before `Detect`, the environment does not know ball position.
* `Align` and `PickUp` fail unless `Detect` is called first.
* Goal pose is always known internally.
* Wrist camera publishes image data for perception or RL.

---

# RL Integration

An RL agent can:

* Treat each ROS2 service as a discrete action.
* Subscribe to wrist camera images for observations.
* Replace stub logic with motion control or learned policies.

---

# Common Issues

## Gazebo does not open

Ensure:

```bash
source /opt/ros/humble/setup.bash
```

## Services not visible

```bash
ros2 service list
```

If missing, re-source workspace:

```bash
source ~/ros2_ws/install/setup.bash
```

## Camera topic missing

Ensure:

* `ros-humble-franka-description` is installed
* `panda_with_wrist_camera.urdf.xacro` is present in `urdf/`
* You launched with:

```bash
ros2 launch franka_pick_place_env franka_env.launch.py
```