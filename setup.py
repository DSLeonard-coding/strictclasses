import setuptools

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()


exec(open('strictdataclasses/version.py').read())

setuptools.setup(
    name='strictdataclasses',
    version=__version__,
    author='Doug Leonard',
    author_email='dleonard.dev@gmail.com',
    description='Dataclasses with checks',
    long_description="""Provides full dataclass functionality and adds checks for writing to undeclared or 
    const (all caps) class or instance attributes. """,
    long_description_content_type="text/markdown",
    url='https://gitlab.com/douglas.s.leonard/strictdataclasses',
    project_urls = {
        "Bug Tracker": "https://gitlab.com/douglas.s.leonard/strictdataclasses"
    },
    license='MIT',
    packages=['strictdataclasses'],
    install_requires=["qx @ git+https://gitlab.com/douglas.s.leonard/qx.git@v1.1.0#egg=qx"],
)
