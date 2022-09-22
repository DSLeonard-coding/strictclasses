Basically this allows python classes where all attributes are declared up top and enforeced.
No mispelled assignments are possible, no declarations in random places, no (accidental) shadowing of class variables.
It uses the dataclass syntax for declaration and uses the resulting dataclass dictionary as the basis for some of the enforcement.

Testclass.py implements a base class and derived class and runs four tests, one on each with protections off and on, and then runs timing tests on the base class versions.

encapsulation_test.py demonstrates a number of methods for properties/encapsulation and their issues with @dataclass/@strictdataclass  Details are described in the wiki linked from the top of the repo page.

Details, from the strictdataclass docstring:

    """ The @strictdataclass decorator
    
    Provides full dataclass functionality and adds checks for writing to undeclared or const (all caps) 
    class or instance attributes.  This includes prevention of shadowing class variables with instance variables 
    of the same name.  Other checks could also be available if you live in the future. General wisdom is private 
    enforcement is fundamentally impossible though, based largely, it seems, on the independence of objects from their class.
    
    Note: dataclasses provide uniform attribute declaration and initialization, comparisson methods, etc.
    
    Apply it like:
    @strictdataclass(args)
    def MyClass():
        ....
    
    Arguments:...
    strict_names: bool   Check for assignment to undecalared/shadowed attributes/ClassVars.  Defualt: True
    strict_const: bool   Check for assignment to UPERCASE attributes.  Defualt: False
    All other args are passed directly to dataclasses.dataclass() and are documented there.
    Only keyword args are accepted.
    
    Notes:
    As for @dataclass, @strictdataclass uses __post_init__ (not __init__) for user initializations.  However most simple initializations
    should be done in the declaration, using the auto-generated __init__.
    
    Inheritance:
    It works, but derived class should only use the @dataclass decorator, probably with the same options for best luck.
    This is probably a bug, sort of.  But everything strictclass needs is inherited from the baseclass anyway.
    
    Inheritance of behavior is basically forced, although it is probably possible to bypass instance variable checks by calling 
    super(base,self).__setattr__(name,value) in __setattr__.  Class variable checks can't be bypassed easily.
    
    Limitations:
    Presently does not prevent shadowing base ClassVars with derived class instance variable.
    Requires fetching base-class annotations, on TODO list.

    """ 
    
