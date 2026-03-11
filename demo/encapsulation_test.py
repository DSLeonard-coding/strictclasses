#!/bin/python3
# D. Leonard, encapsulation tests for stricdataclasses.
#inspired largely from here: https://florimond.dev/en/posts/2018/10/reconciling-dataclasses-and-properties-in-python/
# As far as I care, use any of these techniques as you wish.
# I guess the file as a whole MIT expat extent it's mine to say so.

from dsleonard_strictclasses import strictdataclass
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

@dataclass
class Vehicle_6:

    wheels: int  = 2  # only need one variable.

    #Setter for all attributes:
    def __setattr__(self, name, value):
        if (name == "wheels") and (value <1):  # sanitize wheels here:
            value=1
        #if (name == something_else):
        #    ...
        print("set_attr")
        super(self.__class__, self).__setattr__(name, value)  # call the default setter, non-recursive

    def set_eight_wheels(self):
        print("setting 8 wheels")
        self.__dict__["wheels"] = 8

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
    print ("Default initialized vehicle:")
    v = auto()
    print(v)
    print(v.wheels)

    print ("Initialized with 6 wheels:")
    v = auto(wheels=6)
    print(v)
    print(v.wheels)

    print("Attempting to add a wheel through setter")
    try:
        v.wheels = 7
    except NameError:
        print("Could not set wheels property")
    else:
        print(v)
        print(v.wheels)

    try:
        v.set_eight_wheels()
    except Exception as e:
        print("Could not set 8 wheels ",e)
        print(v.wheels)
    else:
        print(v)
        print(v.wheels)


print_auto(Vehicle_1)
print_auto(Vehicle_2)
print_auto(Vehicle_3)
print_auto(Vehicle_4)
print_auto(Vehicle_5)
print_auto(Vehicle_6)


print("\nPrinting Vehicle_7")
print("\nDefault initializing as car")
v = Vehicle_7()
print(v)
print(f"is bike: {v.is_bike})")
print("Initializing as a bike")
v = Vehicle_7(is_bike=True)
print(v)
print(f"is bike: {v.is_bike})")
print("Converting to car with property setter")
v.is_bike=False
print(v)
print(f"is bike: {v.is_bike})")

auto = Vehicle_6()
auto.set_eight_wheels()
print(auto)
