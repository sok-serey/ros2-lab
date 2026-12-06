from setuptools import find_packages, setup

package_name = 'hello_dclab'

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
    description='Session 2 - first ROS 2 nodes',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'hello_node = hello_dclab.hello_node:main',
            'talker = hello_dclab.talker:main',
            'listener = hello_dclab.listener:main',
        ],
    },
)
