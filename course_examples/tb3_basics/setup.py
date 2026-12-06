from setuptools import find_packages, setup

package_name = 'tb3_basics'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='SREY Sokserey',
    maintainer_email='sokserey@todo.todo',
    description='Session 3 - drive and sense with TurtleBot3',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'move_forward = tb3_basics.move_forward:main',
            'scan_reader = tb3_basics.scan_reader:main',
            'odom_reader = tb3_basics.odom_reader:main',
            'stop_before_wall = tb3_basics.stop_before_wall:main',
        ],
    },
)
