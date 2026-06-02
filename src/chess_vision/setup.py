from setuptools import find_packages, setup

package_name = 'chess_vision'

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
    maintainer='junior',
    maintainer_email='ngokojunior34-2@yahoo.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': ['camera_viewer = chess_vision.camera_viewer:main',
                            'detect_board = chess_vision.detect_board:main',
                            'board_state = chess_vision.board_state:main',
                            'calib_images = chess_vision.calib_images:main',
        ],
    },
)
