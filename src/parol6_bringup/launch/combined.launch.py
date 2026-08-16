import os
from launch import LaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Loads urdf.xacro, srdf, kinematics.yaml, joint_limits.yaml,
    # moveit_controllers.yaml -- everything under parol6_moveit/config --
    # into one config object.
    moveit_config = (
        MoveItConfigsBuilder("parol6", package_name="parol6_moveit")
        .robot_description(file_path="config/parol6.urdf.xacro")
        .to_moveit_configs()
    )

    # ros2_controllers.yaml lives in parol6_controller (NOT parol6_moveit)
    # -- this is the file ros2_control_node itself needs. Do not confuse
    # this with moveit_controllers.yaml, which is a different file with a
    # different schema, used only by move_group/RViz below.
    ros2_controllers_yaml = os.path.join(
        get_package_share_directory('parol6_controller'),
        'config',
        'ros2_controllers.yaml',
    )

    # 1. Publishes TF from joint_states + robot_description
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[moveit_config.robot_description],
    )

    # 2. Fake/mock hardware controller manager -- publishes /joint_states
    #    in absence of real hardware. Gets robot_description (to know the
    #    joint/interface structure) + ros2_controllers.yaml (to know which
    #    controllers to load). NOTHING moveit-related goes here.
    ros2_control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[
            moveit_config.robot_description,
            ros2_controllers_yaml,
        ],
        output="screen",
    )

    # 3. Controller spawners
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
    )
    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["parol6_arm_controller"],
    )

    # 4. The planning brain -- gets the FULL moveit config, including
    #    moveit_controllers.yaml (via to_dict()). This is the ONLY place
    #    moveit_controllers.yaml should ever be loaded.
    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            moveit_config.to_dict(),
            {"publish_robot_description_semantic": True},
        ],
    )

    # 5. RViz -- MoveIt planning panel + robot model
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        output="screen",
        arguments=["-d", str(moveit_config.package_path / "config" / "moveit.rviz")],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.planning_pipelines,
            moveit_config.joint_limits,
        ],
    )

    # 6. Second RViz -- plain model + TF only
    rviz_display_only_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2_display_only",
        output="screen",
        arguments=["-d", str(moveit_config.package_path / "config" / "display_only.rviz")],
        parameters=[moveit_config.robot_description],
    )

    return LaunchDescription([
        robot_state_publisher,
        ros2_control_node,
        joint_state_broadcaster_spawner,
        RegisterEventHandler(
            OnProcessExit(
                target_action=joint_state_broadcaster_spawner,
                on_exit=[arm_controller_spawner],
            )
        ),
        move_group_node,
        rviz_node,
        rviz_display_only_node,
    ])