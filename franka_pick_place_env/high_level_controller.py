import rclpy
from rclpy.node import Node

from std_srvs.srv import Trigger
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import Image


class FrankaHighLevelController(Node):
    def __init__(self):
        super().__init__('franka_high_level_controller')

        # --- Known goal pose (e.g., center of green box) ---
        self.goal_pose = PoseStamped()
        self.goal_pose.header.frame_id = 'world'
        self.goal_pose.pose.position.x = 0.7
        self.goal_pose.pose.position.y = 0.0
        self.goal_pose.pose.position.z = 0.45
        self.goal_pose.pose.orientation.w = 1.0  # straight down

        # --- Wrist camera on end-effector/wrist (topic assumed) ---
        self.image_sub = self.create_subscription(
            Image,
            '/franka/wrist_camera/image_raw',
            self.image_callback,
            10
        )

        # --- Ball state: initially unknown ---
        self.ball_found = False
        self.ball_pose = PoseStamped()
        self.ball_pose.header.frame_id = 'world'

        # --- Action-space services ---
        # Command: Move to
        self.move_to_srv = self.create_service(Trigger, 'move_to_goal', self.handle_move_to_goal)
        # Command: Detect
        self.detect_srv = self.create_service(Trigger, 'detect', self.handle_detect)
        # Command: Pick up
        self.pickup_srv = self.create_service(Trigger, 'pick_up', self.handle_pick_up)
        # Command: Drop
        self.drop_srv = self.create_service(Trigger, 'drop', self.handle_drop)
        # Command: Align
        self.align_srv = self.create_service(Trigger, 'align', self.handle_align)

        self.get_logger().info('High-level controller ready (MoveTo/Detect/Align/PickUp/Drop).')

    # ========== Camera callback (hook for future vision/RL) ==========
    def image_callback(self, msg: Image):
        # Later: RL or CV model can use these images.
        # Env logic itself does not cheat from this callback.
        pass

    # ========== MoveTo: move to known goal pose (logical action) ==========
    def handle_move_to_goal(self, request, response):
        # Here you would call motion planning / low-level controller.
        # For now: just log and succeed to satisfy the action space.
        self.get_logger().info(
            f'MoveTo: moving to known goal pose (green box) at '
            f'({self.goal_pose.pose.position.x:.3f}, '
            f'{self.goal_pose.pose.position.y:.3f}, '
            f'{self.goal_pose.pose.position.z:.3f}).'
        )

        response.success = True
        response.message = 'Moved to goal (logical stub).'
        return response

    # ========== Detect: find ball location (initially unknown) ==========
    def handle_detect(self, request, response):
        self.get_logger().info('Detect: scanning with wrist camera for green ball.')

        # Environment rule:
        #   Before Detect -> ball_found == False (object location unknown to env)
        #   After Detect  -> ball_found == True  (env has a pose for object)
        #
        # Here we assign a fake pose; you can replace this with
        # Gazebo ground truth or vision later without changing the API.
        self.ball_found = True
        self.ball_pose.pose.position.x = 0.5
        self.ball_pose.pose.position.y = 0.3
        self.ball_pose.pose.position.z = 0.45
        self.ball_pose.pose.orientation.w = 1.0

        self.get_logger().info(
            f'Detect: ball pose now known to env at '
            f'({self.ball_pose.pose.position.x:.3f}, '
            f'{self.ball_pose.pose.position.y:.3f}, '
            f'{self.ball_pose.pose.position.z:.3f}).'
        )

        response.success = True
        response.message = 'Ball detected (logical stub; pose stored).'
        return response

    # ========== Align: align end-effector with detected object ==========
    def handle_align(self, request, response):
        if not self.ball_found:
            response.success = False
            response.message = 'No ball detected yet. Call Detect first.'
            return response

        self.get_logger().info(
            f'Align: aligning EE over ball at '
            f'({self.ball_pose.pose.position.x:.3f}, '
            f'{self.ball_pose.pose.position.y:.3f}, '
            f'{self.ball_pose.pose.position.z:.3f}).'
        )
        # Later: use camera feedback and ball_pose to refine EE pose.

        response.success = True
        response.message = 'Aligned over ball (logical stub).'
        return response

    # ========== PickUp: close gripper / move down over ball ==========
    def handle_pick_up(self, request, response):
        if not self.ball_found:
            response.success = False
            response.message = 'Cannot pick up: ball not detected.'
            return response

        self.get_logger().info(
            f'PickUp: moving down and grasping ball at '
            f'({self.ball_pose.pose.position.x:.3f}, '
            f'{self.ball_pose.pose.position.y:.3f}, '
            f'{self.ball_pose.pose.position.z:.3f}).'
        )
        # Later: send EE motion + gripper-close command.

        response.success = True
        response.message = 'Picked up ball (logical stub).'
        return response

    # ========== Drop: move over goal and open gripper ==========
    def handle_drop(self, request, response):
        self.get_logger().info(
            f'Drop: moving to goal at '
            f'({self.goal_pose.pose.position.x:.3f}, '
            f'{self.goal_pose.pose.position.y:.3f}, '
            f'{self.goal_pose.pose.position.z:.3f}) and releasing ball.'
        )
        # Later: move to goal_pose + gripper-open.

        response.success = True
        response.message = 'Dropped ball in box (logical stub).'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = FrankaHighLevelController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()