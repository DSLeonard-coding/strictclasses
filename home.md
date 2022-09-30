
## Motivation

So.  I'm new to Python, which seems great, but coming mostly from C++, the lack of enforcement of declared intent is frustrating.  Public interface variables especially should be declared "at the top" to document them preferably with a default initialization, and misspelled variables shouldn't be accepted silently.  You shouldn't access a different variable if you are reading a name (class variable) than if you are assigning to the same name (instance variable)!!  It's nice if constants are constant, even if the compile-time optimization isn't an issue.  

## Background: Dataclasses  
This is nice anyway, but it happens to encourage good habits for declaring variables at the top, without needing to define them again immediately below in the \_\_init__.  Default initialization of instance variables can be defined at declaration at top-level code in the class.  It also creates a dictionary of those variables, including information such as if they are class variables or not.  You can read all about it here: https://docs.python.org/3/library/dataclasses.html

## Strictclasses  

This builds on dataclasses by using its dictionary (\_\_dataclass_fields__) to make sure that no other variables are assigned elsewhere.  This prevents assigning to mis-spelled instance variables.  You can still extend a class, but you can use inheritance, composition, or plain old copying of data from it to whatever you need, or of course, get the class itself edited.  These all make the extension explicit and deliberate.
Additionally, shadowing class variables (in the C++ static sense) is prevented (by slightly different means) and enforcement of all caps variable constness is implemented if requested.  Details of use are in the main README.md.


## Properties and Encapsulation

Properties are said by some to not play quite right with dataclasses:  https://florimond.dev/en/posts/2018/10/reconciling-dataclasses-and-properties-in-python/  

Below and I show a simple class of the style shown there, with properties, rewritten in many slightly different forms numbered 1 through 6, and an expanded example, 7.  In some version these are included in ecnapsulation_test.py in the repo.  All of these work the same with @dataclass as with @strictdataclasses as the encapsulation issues are the same for both.

Breaking it down:  The Vehicle_1 class (call it V1) is a stardard class with a property, no problem.  V2 adds the @strictdataclass decorator to the class, also fine, and that automatically adds the \_\_repr__ output from dataclasses making the handy printout of the class as shown.  Some people object to exposing _wheels in that, and V3, for better or worse, mutes that with the option noted in its comment. There's nothing exciting so far.   

However these clobber a great feature of dataclasses, that it provides a way to define initialization at declaration.  We overrode the auto-generated \_\_init__ that it creates, for _all_ attributes, and thus the ability to provide inital values in the declartions.  :(

V4 is the straightforward solution to that, which I made using dataclasses's \_\_post_init__, used by @dataclass for exactly this purpose. Because of the conflict between the attribute name and property name, and @dataclass apparently leaking this through to __post_init__, a slightly ugly check is needed there, but __still, this works OK__, and it's kind of the vanilla solution. 

V5: In the comments at the link above, mortlind offers an argualbly slightly cleaner syntax.  By assigning the property outside of the class, name collision within the class is mostly avoided, and the ugly check isn't needed.  __This works too, maybe better.__  I don't know how linters treat it (a concern also raised in those comments).  Name collision isn't entirely avoided though.  We do still need a separate _wheels.  Trying to assign directly to self.wheels in a method causes a conflict with the property name still, so we have the wheels and _wheels attributes as well as the wheels property.  It's a bit redundant.

V6: __The best way__. Don't use properties at all. The previous examples are too simple, so I add a sanitization step to the setter to demonstrate an actual encapsulation usage. The point is even with this, we don't need a separate private/protected variable.  In python a variable can name a public read/write interface but still have its own value completely encapsulated using the same name internally.  That's because __setattr__ and __getattr__ can intercept all assignments.  This has several advantages.  One is that if you start with no encapsulation, then when adding it later, there's no need to rename references to the variable even in the internal class methods.  Another is that getters often are trivial, and this methods allows trivial getters without code since there's no need to fetch private copy. Finally, setters too require slightly less boilerplate. 

V7 is just an example of V6, with a little different setter functionality.  is_bike is now our public attribute.  It is set and can be read, and again requires no explicitly private version of itself.  The _wheels attribute has no direct public interface of its own, and is private but is another layer of derived detail in this example.  It could be either public or private and included in the repr or not.  We could make a getter for it and not a direct setter.  But it is not a boilerplate private version of a public name.  That's simply not needed in this approach.


And here are the actual codes and outputs for reference, in a ready to use file format.  The

```python
#!/bin/python3
# D. Leonard, encapsulation tests for stricdataclasses.
#inspired largely from here: https://florimond.dev/en/posts/2018/10/reconciling-dataclasses-and-properties-in-python/
# As far as I care, use any of these techniques as you wish.
# I guess the file as a whole MIT expat extent it's mine to say so.

from strictclasses import strictdataclass
from typing import ClassVar
from dataclasses import dataclass, field, InitVar

# Just a class with properities


class Vehicle_1:

    _wheels: int

    def __init__(self, wheels: int =2):
        self._wheels = wheels  # self.wheels also works, calling the setter.

    @property
    def wheels(self) -> int:
        return self._wheels

    @wheels.setter
    def wheels(self, wheels):
        self._wheels = wheels

#Just make it a strictdataclass


@strictdataclass                    # added this
class Vehicle_2:

    _wheels: int

    def __init__(self, wheels: int =2):
        self._wheels = wheels

    @property
    def wheels(self) -> int:
        return self._wheels

    @wheels.setter
    def wheels(self, wheels):
        self._wheels = wheels

#Just change the repr option


@strictdataclass
class Vehicle_3:

    _wheels: int = field(init=False, repr=False)  # disable repr

    def __init__(self, wheels: int =2):
        self._wheels = wheels

    @property
    def wheels(self) -> int:
        return self._wheels

    @wheels.setter
    def wheels(self, wheels):
        self._wheels = wheels

#Now don't clobber __init__
#My first solution, just post_init with a catch.


@strictdataclass
class Vehicle_4:

    wheels: InitVar[int]
    _wheels: int = field(init=True, default=2, repr=False)  # now initialized

    def __post_init__(self, wheels):   # override the init:
        if not isinstance(wheels, property):  # wheels attribute and property clash a bit.
            self._wheels = wheels

    @property
    def wheels(self) -> int:
        return self._wheels

    @wheels.setter
    def wheels(self, wheels):
        self._wheels = wheels


#mortlind's solution:
@strictdataclass
class Vehicle_5:

    wheels: int = 2
    _wheels: int = field(init=False, repr=False)  # now initialized

    def get_wheels(self) -> int:
        return self._wheels

    def set_wheels(self, wheels):
        self._wheels = wheels


Vehicle_5.wheels = property(Vehicle_5.get_wheels, Vehicle_5.set_wheels)

# My solution, no private variable needed, less boiler plate.


@strictdataclass
class Vehicle_6:

    wheels: int  = 2  # only need one variable.

    #Setter for all attributes:
    def __setattr__(self, name, value):
        if (name == "wheels") and (value <1):  # sanitize wheels here:
            value=1  
        #if (name == something_else):
        #    ...
        super(self.__class__, self).__setattr__(name, value)  # call the default setter, non-recursive

    #We get default getter behavior for free!! or could use __getattribute__.


@strictdataclass
class Vehicle_7:  # my solution, but a more involved example with some real setter logic

    is_bike: bool = False
    # _wheels COULD be default initialized here, but it should come before is_bike then, or it will override it.
    #It gets a default anyway via the default value of is_bike, so better to place that logic fully in the setter and don't initialize here:
    _wheels: int  = field(init=False, repr=True)

    def __setattr__(self, name, value):
        super(self.__class__, self).__setattr__(name, value)  # this calls the default setter, non-recursive
        if name == "is_bike":
            if self.is_bike:
                self._wheels = 2
            else:
                self._wheels = 4


def print_auto(auto):
    print("\nPrinting: ", auto.__name__)
    v = auto()
    print(v)
    print(v.wheels)

    v = auto(wheels=6)
    print(v)
    print(v.wheels)


print_auto(Vehicle_1)
print_auto(Vehicle_2)
print_auto(Vehicle_3)
print_auto(Vehicle_4)
print_auto(Vehicle_5)
print_auto(Vehicle_6)

print("\nPrinting Vehicle_7")
v = Vehicle_7()
print(v)
print(v.is_bike)
v = Vehicle_7(is_bike=True)
print(v)
print(v.is_bike)
```
```
Printing:  Vehicle_1
<__main__.Vehicle_1 object at 0x7f28a34a3d60>
2
<__main__.Vehicle_1 object at 0x7f28a34a8130>
6

Printing:  Vehicle_2
Vehicle_2(_wheels=2)
2
Vehicle_2(_wheels=6)
6

Printing:  Vehicle_3
Vehicle_3()
2
Vehicle_3()
6

Printing:  Vehicle_4
Vehicle_4()
2
Vehicle_4()
6

Printing:  Vehicle_5
Vehicle_5(wheels=2)
2
Vehicle_5(wheels=6)
6

Printing:  Vehicle_6
Vehicle_6(wheels=2)
2
Vehicle_6(wheels=6)
6

Printing Vehicle_7
Vehicle_7(is_bike=False, _wheels=4)
False
Vehicle_7(is_bike=True, _wheels=2)
True
```

