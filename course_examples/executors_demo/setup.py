from setuptools import find_packages, setup

package_name = 'executors_demo'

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
    description='Session 8 - executors and callback groups',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'blocking_demo = executors_demo.blocking_demo:main',
            'groups_demo = executors_demo.groups_demo:main',
            'adder_server = executors_demo.adder_server:main',
            'deadlock_demo = executors_demo.deadlock_demo:main',
        ],
    },
)
