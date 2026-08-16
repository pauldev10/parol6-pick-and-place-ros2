from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    urdf_arg = DeclareLaunchArgument(
        'urdf_file',
        default_value=PathJoinSubstitution(
            [
                FindPackageShare('parol6_description'),
                'urdf',
                'parol6_with_tools.xacro'
            ]
        ),
        description='Path to the URDF/xacro file to display'
    )

    tool_arg = DeclareLaunchArgument(
        'tool',
        default_value='pneumatic',
        description='Tool to mount: none, pneumatic, ssg48, msg, vacuum'
    )

    tool_variant_arg = DeclareLaunchArgument(
        'tool_variant',
        default_value='vertical',
        description='Tool variant'
    )

    robot_description = ParameterValue(
        Command([
            'xacro ',
            LaunchConfiguration('urdf_file'),
            ' tool:=',
            LaunchConfiguration('tool'),
            ' tool_variant:=',
            LaunchConfiguration('tool_variant'),
        ]),
        value_type=str
    )

    return LaunchDescription([
        urdf_arg,
        tool_arg,
        tool_variant_arg,

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[
                {
                    'robot_description': robot_description
                }
            ],
        ),

        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen',
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',

        ),
    ])