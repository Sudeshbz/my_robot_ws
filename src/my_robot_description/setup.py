from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'my_robot_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        # Marker dosyası
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        # package.xml
        ('share/' + package_name, ['package.xml']),
        # Launch dosyaları
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        # URDF/Xacro dosyaları
        ('share/' + package_name + '/urdf', glob('urdf/*.xacro')),
        # Konfigürasyon dosyaları
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        # Dünya dosyaları
        ('share/' + package_name + '/worlds', glob('worlds/*.world')),
        # RViz konfigürasyonları
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
        # Web dosyaları
        ('share/' + package_name + '/web', glob('web/*.html')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sude',
    maintainer_email='sude@todo.todo',
    description='Basic robot description package using URDF/Xacro with web interface',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'wasd_teleop = my_robot_description.wasd_teleop:main',
        ],
    },
)