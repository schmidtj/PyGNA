from setuptools import setup

with open("README.md") as file:
    long_description = file.read()

setup(
    name="PyGNA",
    version="0.9.0",
    description="A python implementation of Generative Network Automata",
    long_description=long_description,
    author="Jeffrey Schmidt",
    author_email="jschmid1@binghamton.edu",
    license="BSD",
    url="http://gnaframework.sourceforge.net",
    python_requires=">=3.12",
    install_requires=[
        "GTrie>=0.1,<0.2",
        "networkx>=3.7,<4",
        "matplotlib",
        "numpy",
        "scipy",
    ],
    packages=["PyGNA", "PyGNA.tests", "PyGNA.tutorial"],
)
