from setuptools import find_packages, setup

package_name = 'distance_monitor'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'distance_sensor = distance_monitor.distance_sensor:main',
            'distance_filter = distance_monitor.distance_filter:main',
            'approach_server = distance_monitor.approach_server:main',
            'approach_client = distance_monitor.approach_client:main',
        ],
    },
  
)
