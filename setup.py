#!/usr/bin/env python3
"""
Setup script for Agent Learning System
"""

from setuptools import setup, find_packages
import os

# Read README
readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
with open(readme_path, 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='agent-learning-system',
    version='1.0.0',
    author='Hermes Agent Learning System',
    author_email='contact@hermes-ai.dev',
    description='Self-evolving AI Agent Learning Framework with skill management, memory system, and autonomous optimization',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/hermes-ai/agent-learning-system',
    packages=find_packages(exclude=['tests', 'tests.*', 'examples', 'examples.*']),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
    python_requires='>=3.8',
    install_requires=[
        'networkx>=2.8.0',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=3.0.0',
            'black>=22.0.0',
            'flake8>=4.0.0',
            'mypy>=0.950',
        ],
    },
    entry_points={
        'console_scripts': [
            'agent-learning=agent_learning_system.cli:main',
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
