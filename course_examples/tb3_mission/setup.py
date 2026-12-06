import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'tb3_mission'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='SREY Sokserey',
    maintainer_email='sokserey@todo.todo',
    description='Mini-project - TurtleBot3 odometry mission through a door',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'mission = tb3_mission.mission:main',
        ],
    },
)
