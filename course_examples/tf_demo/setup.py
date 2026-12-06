import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'tf_demo'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='SREY Sokserey',
    maintainer_email='sokserey@todo.todo',
    description='Session 7 - TF2, URDF and RViz',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'static_frame = tf_demo.static_frame:main',
            'carrot_frame = tf_demo.carrot_frame:main',
            'frame_listener = tf_demo.frame_listener:main',
        ],
    },
)
