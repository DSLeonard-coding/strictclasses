Notice:  This is alpha code.  There is no garuantee of version compatibility at all, or of anything really.

Basically this allows python classes where all attributes are declared up top and enforeced.
No mispelled assignments are possible, no declarations in random places, no (accidental) shadowing of class variables.
It uses the dataclass syntax for declaration and uses the resulting dataclass dictionary as the basis for some of the enforcement.

demo/testclass.py implements a base class and derived class and runs four tests, one on each with protections off and on, and then runs timing tests on the base class versions.

demo/encapsulation_test.py demonstrates a number of methods for properties/encapsulation and their issues with @dataclass/@strictdataclass  Details are described in the wiki linked from the top of the repo page.

### Installation

Directly from git:
```
pip install https://gitlab.com/douglas.s.leonard/strictdataclasses/-/archive/master/strictdataclasses-master.tar
```
or from your clone's root directory:
```
pip install .
```
from a python script requiring it you can garuantee installation this way at the top:

```python
import subprocess  
def install(package,source=None):
    if source is None:
        source=package
    try:
        __import__(package)
    except:
        subprocess.check_call([sys.executable, "-m", "pip", "install", source])

if __name__ == "__main__":
    install("strictdataclasses","https://gitlab.com/douglas.s.leonard/strictdataclasses/-/archive/v1/strictdataclasses-v1.tar")
```


Details, from the strictdataclass docstring:
```
    """ The @strictdataclass decorator
    
    Provides full dataclass functionality and adds checks for writing to undeclared or const (all caps) 
    class or instance attributes.  This includes prevention of shadowing class variables with instance variables 
    of the same name.  Other checks could also be available if you live in the future. General wisdom is private 
    enforcement is fundamentally impossible though, based largely, it seems, on the independence of objects from their 
    class.
    
    Note: dataclasses provide uniform attribute declaration and initialization, comparison methods, etc.
    
    Apply it like:

        from strictdataclasses import strictdataclass
        from dataclasses import dataclass, field
        from typing import ClassVar

        @strictdataclass(<args>)
        def MyClass():
                myclassvar : ClassVar[int] = 5
                MYCONST :  str = "Hello World"
                _myprivatevar : int = field(init=True, default=0,compare=False,repr=False)
                ...
    
        #Optionally...
        @dataclass
        def MyDerivedClass(MyClass)
           ...

    @strictcdataclass enforces that ALL class/instance variables must be declared in the @dataclass manner, 
    using field to provide additional controls as needed.  It uses @dataclass to incorporate auto-generated __init__, 
    and additional user initializations should be in __post_init__.  Writing your own __init__ will destroy the 
    auto-generated init. Normally most simple initializations should be accomplished through the declaration, 
    which invokes the auto __init__ behavior.

    Arguments (<args>):...
    strict_names: bool   Check for assignment to undecalared/shadowed attributes/ClassVars.  Defualt: True
    strict_caps: bool   Check for assignment to UPERCASE attributes.  Defualt: False
    All other args are passed directly to dataclasses.dataclass() and are documented there.
    Only keyword args are accepted.
    
    
    Inheritance:
    It works, but derived class should only use the @dataclass decorator, probably with the same options for best luck.
    This is probably a bug, sort of.  But everything strictclass needs is inherited from the baseclass anyway.
    
    Inheritance of behavior is basically forced, although it is probably possible to bypass instance variable checks by
    calling super(base,self).__setattr__(name,value) in __setattr__.  Class variable checks can't be bypassed easily.
    
    """
