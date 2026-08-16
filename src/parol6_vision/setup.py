from setuptools import find_packages, setup

package_name = 'parol6_vision'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='paul',
    maintainer_email='you@example.com',
    description='Color detection and ArUco marker detection nodes for the PAROL6 sorting project',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # add entries here as you write nodes, e.g.:
            # 'color_detector = parol6_vision.color_detector:main',
            # 'aruco_detector = parol6_vision.aruco_detector:main',
        ],
    },
)
