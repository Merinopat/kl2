# setup.py
from setuptools import setup, find_packages

setup(
    name='konstruktionslehre2',
    version='0.1',
    packages=find_packages(),
    install_requires=[
        "pint",  'numpy', 'matplotlib', 'pandas',
    ],
)
