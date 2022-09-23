# strictdataclass decorator by D. S. Leonard 2022
# Creates a dataclass with protection (by default) against modifying undeclared class or instance attributes
#  and with optional enforcement of constantness on all caps attributes
# The decorator is @strictdataclass

# MIT EXPAT license
#
#Copyright (c) 2022 Douglas Leonard
#
#Permission is hereby granted, free of charge, to any person obtaining a copy
#of this software and associated documentation files (the "Software"), to deal
#in the Software without restriction, including without limitation the rights
#to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#copies of the Software, and to permit persons to whom the Software is
#furnished to do so, subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#SOFTWARE.
#
##########
#  That's the legal version.  Generally using the method to inspire other scripts requires no reference, but credit for the approach is appreciated.
#


from dataclasses import dataclass, field
from typing import ClassVar
#import traceback
from types import FunctionType
from re import search
from textwrap import dedent


#def strictdataclass(cls):
def strictdataclass(in_cls=None, *args, **kwargs):
    """ The @strictdataclass decorator
    
    Provides full dataclass functionality and adds checks for writing to undeclared or const (all caps) 
    class or instance attributes.  This includes prevention of shadowing class variables with instance variables 
    of the same name.  Other checks could also be available if you live in the future. General wisdom is private 
    enforcement is fundamentally impossible though, based largely, it seems, on the independence of objects from their 
    class.
    
    Note: dataclasses provide uniform attribute declaration and initialization, comparison methods, etc.
    
    Apply it like:

        from strictclasses import strictdataclass
        from dataclasses import dataclass, field
        from typing import ClassVar

        @strictdataclass(<args>)
        def MyClass():
                myclassvar : ClassVar[int] = 5
                MYCONST :  str = "Hello World"
                _myprivatevar : int = field(init=True, default=0,compare=False,repr=false)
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
    strict_const: bool   Check for assignment to UPERCASE attributes.  Defualt: False
    All other args are passed directly to dataclasses.dataclass() and are documented there.
    Only keyword args are accepted.
    
    
    Inheritance:
    It works, but derived class should only use the @dataclass decorator, probably with the same options for best luck.
    This is probably a bug, sort of.  But everything strictclass needs is inherited from the baseclass anyway.
    
    Inheritance of behavior is basically forced, although it is probably possible to bypass instance variable checks by
    calling super(base,self).__setattr__(name,value) in __setattr__.  Class variable checks can't be bypassed easily.
    
    Limitations:
    Presently does not prevent shadowing base ClassVars with derived class instance variable.
    Requires fetching base-class annotations, on TODO list.

    """
    strict_args = {"strict_names": True, "strict_const": False}
    _ID = int("ea00314cf7344ccc8065d6bdf89d60bf", 16)  # More unique than metaclass name

    def build_validate():
        """ A function object to piecewise string-together the __setattr validator based on decorator args 
        
        Keeps extra runtime logic out of the validator.  This part is far easier in C++ :P"""

        funcstring = dedent("""
            def validate(self, name, value):
                pass  # minimal implementation
            """)
        if ("strict_names" in strict_args) and (strict_args["strict_names"] == True):
            funcstring += dedent(f"""
            # This comment forces the indent level :P
                #if ( name != "_initialized"): # and hasattr(self,"_initialized")):
                is_error=False
                if  ((name.startswith('__') and name.endswith('__'))):
                    pass
                elif (name not in self.__dataclass_fields__):
                    is_error=True
                #__dataclass_fields only exists on instance, doesn't apply to ClassVars:
                elif ( name in self.__annotations__ and str(self.__annotations__[name]).startswith("typing.ClassVar")):
                    #Dont' set a classvar name with instance __setattr__
                    #In instance __setattr__, type(self) is StrictClass which contains class_ID
                    #In class __setattr__, self is StrictClass but type(self) is type, which doesn't contain class_ID
                    if hasattr(type(self).__class__,"class_ID") and type(self).__class__.class_ID == {_ID}:
                        is_error=True
                if is_error:
                        raise NameError("strictdataclass() prevented setting undefined variable: "
                                +name+" in "+type(self).__name__+
                        "\\n    Use strict_names=False to disable this check\\n")
            """)
        if ("strict_const" in strict_args) and (strict_args["strict_const"] == True):
            #  Alternatively could use a field metadata tag to define constantness? (possible option)
            # or ( "const" in self.__dataclass_fields__[name].metadata   and self.__dataclass_fields__[name].metadata["const"] )
            #
            #We come here once in the instance __init__, but for some reason the attribute is already set in __new__.
            #Need to allow the init pass but block future ones.  On first pass value IS(not just ==) name[value].
            #So just allow all self-assignment. Easier than injecting a __post_init__ toggle.
            funcstring += dedent("""
            # 
                if name.isupper():
                    if (getattr(self, name) is not value):
                        #            and self.__dataclass_fields__[name].metadata["const"]:
                        raise TypeError("strictdataclass() prevented modification of const variable "
                                +name+" in "+type(self).__name__+
                        "\\n    Use strict_const=False to disable this check\\n")
        """)

        class Validate():
            """ The home our validator is be born (exec'ed) in:  """

            def __new__(cls):
                obj = object.__new__(cls)
                obj.__dict__["name"] = ""  # a fake variable seems to make it warm and cozy.
                exec(funcstring, obj.__dict__)  # A bed to lie in: Adds validate as a method.
                return obj
        return Validate().validate

    def _strict_attr(func):
        """ Wrap @strictdataclass validation around the passed instance __setattr__()"""

        def _wrapper(self, name, value):
            validate(self, name, value)
            func(self, name, value)
        return _wrapper

    def _default_setattr(self, name, value):
        super(self.__class__, self).__setattr__(name, value)  # default setter

    class StrictClass(type):
        class_ID = _ID
        """ Metaclass wrapper for the strictdataclass decorator
        
        Input is a dataclass class object (not instance object and not raw class)"""
        #The metaclass __setattr__() sets/validates our decorated-class variables.

        def __setattr__(self, name, value):
            validate(self, name, value)
            super().__setattr__(name, value)

        #Add the validator to new instance __setattr__() to check instance variables:
        def __new__(self, name, bases, dict):  # @ReservedAssignment
            if not '__setattr__' in dict:
                dict['__setattr__'] = _default_setattr  # @ReservedAssignment
            newattr = _strict_attr(dict['__setattr__'])
            del dict['__setattr__']
            dict['__setattr__'] = newattr  # @ReservedAssignment
            return super().__new__(self, name, bases, dict)

    if (in_cls):
        # No args to dataclass: We ARE the decorator.
        # If no args, dataclass will give us default-decorated class that we wrap and return
        validate = build_validate()  # the args ready.  Build the validator.
        dc_cls = dataclass(in_cls)
        return StrictClass(dc_cls.__name__, dc_cls.__bases__, dict(dc_cls.__dict__))
    else:
        # Args passed to dataclass:  We RETURN a decorator.
        # dataclass now constructs/returns a qualified decorator, not a decorated class.
        # So we return an extended decorator, which when called applies to the class cls
        # Obviously :P  ;)
        for arg in list(kwargs.keys()):
            if search("^strict_", arg):
                #intercept our own arguments because they bork dataclass.
                if arg in strict_args:
                    strict_args[arg] = kwargs[arg]
                    del kwargs[arg]
                else:
                    raise NameError(f"Invalid strict_* arg: {arg} passed to strictdataclass")
        validate = build_validate()  # the args ready.  Build the validator.

        def return_decorator(cls):
            dc_cls = dataclass(*args, **kwargs)
            dc_cls = dc_cls(cls)
            return StrictClass(dc_cls.__name__, dc_cls.__bases__, dict(dc_cls.__dict__))
        return return_decorator
