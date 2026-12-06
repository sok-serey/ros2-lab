from setuptools import find_packages, setup

package_name = 'actions_demo'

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
    description='Session 6 - actions: MoveDistance with feedback and cancel',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'move_distance_server = actions_demo.move_distance_server:main',
            'move_distance_client = actions_demo.move_distance_client:main',
        ],
    },
)
