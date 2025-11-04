from setuptools import setup, find_packages

setup(
    name="MyWorkApp",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "kivy==2.1.0",
        "kivymd==1.1.1",
    ],
    author="MyWorkApp Team",
    author_email="app@myworkapp.com",
    description="Система учета рабочих периодов и расчета зарплаты",
    keywords="kivy android work accounting",
    python_requires=">=3.7",
)