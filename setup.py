from setuptools import setup
import os
from glob import glob

package_name = 'franka_pick_place_env'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml', 'README.md']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
        ('share/' + package_name + '/urdf', glob('urdf/*.xacro')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Keshav Anand',
    maintainer_email='kanand39@gatech.edu',
    description='Franka pick-and-place environment with wrist camera and discrete action space.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'high_level_controller = franka_pick_place_env.high_level_controller:main',
        ],
    },
)