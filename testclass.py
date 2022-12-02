#!/bin/python3
#D. Leonard 2022
# A script to test strictdataclasses.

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

from strictdataclasses import strictdataclass
from dataclasses import dataclass, field
from typing import ClassVar

import time
import contextlib

global testclass
global derived


def make_testclass(const, names, use_derived):
    """Test a strictdataclass decorated object with or without a derived class and const or name checking"""

    @strictdataclass(strict_caps=const, strict_names=names)
    class testclass():
        A_CONST_FIELD: int                   =  field(default=5)
        #class testclass():
        #Private  variables to be indirectly initialized
        _state1_private_noinit: str    =  field(init=False, compare=False)
        _state2_private_noinit: str    =  field(init=False, compare=False)
        # Initialized by logic toggle or direct access (customization?):
        state3_public_noinit: str      = field(init=False, repr=False)

        a_classvar: ClassVar[int]      =  5  # same for all instances.
        A_CONST: int                   =  5

        #public instance attributes:
        state2_is_asleep: bool         = True
        state1_has_bacon: bool         = False
        state3_is_hot: bool            = True

        # Who needs property setters.  This is easier anyway:
        def __setattr__(self, name, value):
            super(testclass, self).__setattr__(name, value)  # default setter
            if name in {"state1_has_bacon", "state2_is_asleep"}:
                if self.state1_has_bacon:
                    self._state1_private_noinit = "I have bacon"
                else:
                    self._state1_private_noinit = "I am hungry"
                if self.state2_is_asleep:
                    self._state2_private_noinit = "ZZZZZZZZZZZZ"
                else:
                    self._state2_private_noinit = 'Hello World'
            if name == "state3_is_hot":
                #Only set this one when explicitly requested:
                if self.state3_is_hot:
                    self.state3_public_noinit: str = "Call the Fire Dept.!"
                else:
                    self.state3_public_noinit: str = "Check for frost bite"

        def __post_init__(self, *args, **kwargs):

            try:
                self.another_classvar: ClassVar[int]      =  5  # same for all instances.
            except NameError as err:
                print(err)
                print("PREVENTED: Declaring new classvar in a method\n")
            else:
                print("ALLOWED: Declaring new classvar in a method\n ")

            try:
                #strict_names requires declaration before any method, even dunder methods:
                self.an_init_var: int  = 1
            except NameError as err:
                print(err)
                print("PREVENTED: Initializing undeclared attribute in __post_init__\n")
            else:
                print("ALLOWED: Initializing undeclared attribute in __post_init__\n ")

            #Check if editing class var from instance fools the filter:
            try:
                self.__class__.a_classvar = 10
            except NameError as err:
                print(err)
                print("INCORRECTLY PREVENTED:  Editing classvar from instance method")
            else:
                print("CORRECTLY ALLOWED: Editing classvar from instance method\n ")

    #derived=strictdataclass(testclass,strict_caps=const,strict_names=names)

    #Let's make the test slightly more interesting, a derived class with its own stuff.

#    @strictdataclass(strict_caps=const,strict_names=True)
    @dataclass()
    class derived(testclass):
        derived_classvar: ClassVar[int]  = 0
        A_DERIVED_CONST: int             =  5
#        a_derived_var: int               = field(init=True,default=5)
        _state4_private_noinit: str      = field(init=False, repr=False)
        state4_is_walking: bool          = True

        def __setattr__(self, name, value):
            super().__setattr__(name, value)  # default setter
            if name in {"state4_is_walking"}:
                if self.state4_is_walking:
                    self._state4_private_noinit = "I'm getting tired."
                else:
                    self._state4_private_noinit = "This is relaxing."

    if (use_derived):
        return(derived(A_CONST_FIELD=20))
    else:
        return(testclass(A_CONST_FIELD=20))


def test(const, names, use_derived):  # test a strictdataclass decorated object:

    x = make_testclass(const, names, use_derived)
    print("A_CONST_FIELD",x.A_CONST_FIELD)
    print("A_CONST_FIELD, classvar",x.__class__.A_CONST_FIELD)
    print("               Some strictness checks during Init: \n")

    #See if simple things work:
    print("                Testing basic class operation, \n")
    print("Expect True and three different temperature reports:")
    print("state2_is_asleep: ", x.state2_is_asleep)
    print("state3_public_noinit: ", x.state3_public_noinit)
    #toggle temp:
    x.state3_is_hot = False
    print("state3_public_noinit: ", x.state3_public_noinit)
    #Set temp directly:
    x.state3_public_noinit = "We're comfortably warm."
    print("state3_public_noinit: ", x.state3_public_noinit)

    x.__class__.a_classvar = 10
    #print a classvar
    if (x.__class__.a_classvar == 10):
        print("Successfully modified class variable")

    #print classvar via an instance:
    if (x.a_classvar == 10):
        print("Successfully read class variable via instance\n")

    print("               More strictness checks\n")
    #Test shadowing a class variable:
    try:
        x.a_classvar = 20               # Creates an instance variable!!!
    except NameError as err:
        print(err)
        print("PREVENTED: Shadowing a class variable\n")
    else:
        print("ALLOWED:Shadowing a class variable\n ")
    if(x.a_classvar == 20):
        print("Verified that shadow variable was set on instance")
    if (x.__class__.a_classvar == 10):
        print("Verified that class variable was shadowed, not modified\n")

#    exit(0)

    # Test writing to a constant:
    try:
        x.A_CONST = 7
    except TypeError as err:
        print(err)
        print("PREVENTED: writing to a constant\n")
    else:
        print("ALLOWED: writing to a constant\n ")

    #Test writing to non-existent class variable
    try:
        x.__class__.a_cassvar = 8                # Oops mispelled!
    except NameError as err:
        print(err)
        print("PREVENTED: writing to undeclared class variable\n")
    else:
        print("ALLOWED: writing to undeclared class variable\n ")

    #Test writing to a non-existent instance variable
    try:
        x.testvar = 7
    except NameError as err:
        print(err)
        print("PREVENTED: writing to undeclared instance variable\n")
    else:
        print("ALLOWED: writing to undeclared instance variable\n ")

    #Test these only if testing the derived class:
    if (hasattr(x.__class__, "derived_classvar")):  # effectively checks for the derived class
        try:
            x.derived_classvar = 7               # Creates an instance variable!!!
        except NameError as err:
            print(err)
            print("PREVENTED:Shadowing a DERIVED class variable\n")
        else:
            print("ALLOWED:Shadowing a DERIVED class variable\n ")
        try:
            x.A_DERIVED_CONST = 7
        except TypeError as err:
            print(err)
            print("PREVENTED:  writing to constant variable added in derived class\n")
        else:
            print("ALLOWED: writing to constant variable added in derived class\n ")


#    print (x.A_DERIVED_CONST)
#    x.a_derived_var=7


#print("\n\n\n********Testing base classs with checks disabled******************\n\n\n")
#test(const=False, names=False, use_derived=False)
print("\n\n\n********Testing base class with checks enabled******************\n\n\n")
test(const=True, names=True, use_derived=False)

exit()
print("\n\n\n********Testing DERIVED classs with checks disabled******************\n\n\n")
test(const=False, names=False, use_derived=True)
print("\n\n\n********Testing DERIVED class with checks enabled******************\n\n\n")
test(const=True, names=True, use_derived=True)


print("Running performance test, same tests, 5000 times, base class only. Results fluctuate:")
with contextlib.redirect_stdout(None):
    t0 = time.time()
    for i in range(0, 5000):
        test(const=False, names=False, use_derived=False)
    t1 = time.time()
    dt = t1-t0
print("time without checks: ", dt)
with contextlib.redirect_stdout(None):
    t0 = time.time()
    for i in range(0, 5000):
        test(const=True, names=True, use_derived=False)
    t1 = time.time()
    dt = t1-t0
print("time with checks: ", dt)
