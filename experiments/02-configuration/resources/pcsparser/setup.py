'''Setup for runrunner.'''
from setuptools import setup, find_packages

setup(
    name='pcsparser',
    version='0.0.3',
    packages=find_packages(include=['pcsparser']),
    install_requires=[
        'numpy',
    ]
)
