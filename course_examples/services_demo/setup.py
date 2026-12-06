from setuptools import find_packages, setup

package_name = 'services_demo'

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
    description='Session 5 - services and a custom message',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'add_two_ints_server = services_demo.add_two_ints_server:main',
            'add_two_ints_client = services_demo.add_two_ints_client:main',
            'status_publisher = services_demo.status_publisher:main',
            'turn_server = services_demo.turn_server:main',
            'turn_client = services_demo.turn_client:main',
        ],
    },
)
