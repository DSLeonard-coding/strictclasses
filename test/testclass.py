#!/bin/python3
#D. Leonard 2022
# A script to test strictclasses.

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
# Your existing imports...

"""Test a strictdataclass decorated object with or without a derived class and const or name checking"""

import sys
from dsleonard_strictclasses import strictdataclass
from dataclasses import dataclass, field
from typing import ClassVar

import contextlib
import time
import datetime
import xml.etree.ElementTree as ET
import sys
import traceback

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"



class TestRunner:
    """ Compares a value to an expected value and emits test results
        This was born as a simple assert and a message :)
        Now emits JUnit xml (with some AI help)
    """
    def __init__(self, test_name="strictclass tests"):
        self._fail_flag = False
        self.test_name = test_name
        self.start_time = time.time()
        self.test_cases = []
        self.failures = 0
        self.test_suite = ET.Element("testsuite", name=self.test_name)

    def testval(self, msg, val, expect):
        "tests a value against expectation"
        start = time.time()
        log_msg = f"{msg:<60}: \tGot: {val:<8}Expected: {expect:<8}"
        result_msg = f"{GREEN+'PASSED'+RESET if val == expect else RED+'FAILED'+RESET}"
        print(log_msg + result_msg)
        elapsed = time.time() - start

        test_case = ET.SubElement(
            self.test_suite, "testcase", name=msg, time=str(elapsed))
        if val != expect:
            self.failures += 1
            exc_type, exc_value, exc_traceback = sys.exc_info()
            formatted_traceback = "".join(
                traceback.format_exception(exc_type, exc_value, exc_traceback))
            failure_element = ET.SubElement(
                test_case, "failure", message=str(exc_value), type=exc_type.__name__)
            failure_element.text = formatted_traceback
            self._fail_flag = True
        self.test_cases.append(test_case)  # add the testcase to the list

    def status(self):
        return not self._fail_flag

    def report(self, filename="report.xml") -> bool:
        self.end_time = time.time()
        elapsed_total = self.end_time - self.start_time

        self.test_suite.set("time", str(elapsed_total))
        self.test_suite.set(
            "timestamp", datetime.datetime.utcnow().isoformat())
        self.test_suite.set("tests", str(len(self.test_cases)))
        self.test_suite.set("failures", str(self.failures))
        # No longer recreate testsuite, just update it's attributes.
        tree = ET.ElementTree(self.test_suite)
        try:
            tree.write(filename, encoding="UTF-8", xml_declaration=True)
            print(f"JUnit XML report written to {filename}")
        except Exception as e:
            print(f"Error writing XML report: {e}")

        if self._fail_flag:
            print("                                        Tests" +
                  RED + " FAILED" + RESET)
        else:
            print("\n\n                                        All tests" +
                  GREEN + " PASSED" + RESET + "\n")
        return self.status()



def make_testclass(const, names, use_derived,t:TestRunner):
    """Make a strictdataclass decorated object for testing with or without a derived class
       with optional class and const or name checking applied to the wrapper
    """
    @strictdataclass(strict_caps=const, strict_names=names)
    class testclass():
        A_CONST_FIELD: int                   =  field(default=5)
        #class testclass():
        #Private  variables to be indirectly initialized
        _state1_private_noinit: int    =  field(init=False, compare=False)
        _state2_private_noinit: int    =  field(init=False, compare=False)
        # Initialized by logic toggle or direct access (customization?):
        state3_public_noinit: int      = field(init=False, repr=False)

        a_classvar: ClassVar[int]      =  5  # same for all instances.
        A_CONST: int                   =  5

        #public instance attributes:
        state2_property: bool         = True
        state1_property: bool         = False
        state3_property: bool            = True

        # Who needs property setters.  This is easier anyway:
        def __setattr__(self, name, value):
            super(testclass, self).__setattr__(name, value)  # default setter
            if name in {"state1_property", "state2_property"}:
                if self.state1_property:
                    self._state1_private_noinit = 1
                else:
                    self._state1_private_noinit = 0
                if self.state2_property:
                    self._state2_private_noinit = 1
                else:
                    self._state2_private_noinit = 0
            if name == "state3_property":
                #Only set this one when explicitly requested:
                if self.state3_property:
                    self.state3_public_noinit: str = 1
                else:
                    self.state3_public_noinit: str = 0

        def __post_init__(self, *args, **kwargs):

            try:
                self.another_classvar: ClassVar[int]      =  5  # same for all instances.
            except NameError as err:
                print(err,"\n")
                t.testval("PREVENTED: Declaring new classvar in a method",names,True)
            else:
                print("ALLOWED: Declaring new classvar in a method ",names,False)

            try:
                #strict_names requires declaration before any method, even dunder methods:
                self.an_init_var: int  = 1
            except NameError as err:
                print(err,"\n")
                t.testval("PREVENTED: Initializing undeclared attribute in __post_init__",names,True)
            else:
                t.testval("ALLOWED: Initializing undeclared attribute in __post_init__ ",names,False)

            #Check if editing class var from instance fools the filter:
            try:
                self.__class__.a_classvar = 10
            except NameError as err:
                print(err,"\n")
                t.testval("INCORRECTLY PREVENTED:  Editing classvar from instance method",True,False)
            else:
                t.testval("CORRECTLY ALLOWED: Editing classvar from instance method ",True,True)

    #derived=strictdataclass(testclass,strict_caps=const,strict_names=names)

    #Let's make the test slightly more interesting, a derived class with its own stuff.

#    @strictdataclass(strict_caps=const,strict_names=True)
    @dataclass()
    class derived(testclass):
        derived_classvar: ClassVar[int]  = 0
        A_DERIVED_CONST: int             =  5
#        a_derived_var: int               = field(init=True,default=5)
        _state4_private_noinit: bool      = field(init=False, repr=False)
        state4_property: bool          = True

        def __setattr__(self, name, value):
            super().__setattr__(name, value)  # default setter
            if name in {"state4_property"}:
                if self.state4_property:
                    self._state4_private_noinit = 1
                else:
                    self._state4_private_noinit = 0

    if (use_derived):
        return(derived(A_CONST_FIELD=20))
    else:
        return(testclass(A_CONST_FIELD=20))

def test(const, names:bool, use_derived:bool,t:TestRunner ):  # test a strictdataclass decorated object:
    """
    Run tests on requested base or derived class with requested wrapper options
    """
    x = make_testclass(const, names, use_derived,t=t)
    t.testval("A_CONST_FIELD",x.A_CONST_FIELD,20)
    t.testval("A_CONST_FIELD, classvar",x.__class__.A_CONST_FIELD,5)
    print("               Some strictness checks during Init:\n")

    #See if simple things work:
    print("                Testing basic class operation, \n")
    t.testval("state2_property: ", x.state2_property,1)
    t.testval("state3_public_noinit: ", x.state3_public_noinit,1)
    #toggle temp:
    x.state3_property = 0
    t.testval("state3_public_noinit: ", x.state3_public_noinit,0)
    #Set temp directly:
    x.state3_public_noinit = 2
    print("state3_public_noinit: ", x.state3_public_noinit,2)
    x.__class__.a_classvar = 10
    #print a classvar
    t.testval("Successfully modified class variable",x.__class__.a_classvar,10)

    #print classvar via an instance:
    t.testval("Successfully read class variable via instance",x.a_classvar,10)

    print("               More strictness checks\n")
    #Test shadowing a class variable:
    try:
        x.a_classvar = 20               # Creates an instance variable!!!
    except NameError as err:
        print(err,"\n")
        t.testval("PREVENTED: Shadowing a class variable",names,True)
    else:
        t.testval("ALLOWED:Shadowing a class variable ",names,False)
        t.testval("Verifying shadow variable was set on instance",x.a_classvar,20)
    t.testval("Verifying class variable was not modified",x.__class__.a_classvar,10)

    #Test writing to a non-existent instance variable
    try:
        x.testvar = 7
    except NameError as err:
        print(err,"\n")
        t.testval("PREVENTED: writing to undeclared instance variable",names,True)
    else:
        t.testval("ALLOWED: writing to undeclared instance variable",names,False)

#    exit(0)

    # Test writing to a constant:
    try:
        x.A_CONST = 7
    except TypeError as err:
        print(err,"\n")
        t.testval("PREVENTED: writing to a constant",const,True)
    else:
        t.testval("ALLOWED: writing to a constant ",const,False)

    #Test writing to non-existent class variable
    try:
        x.__class__.a_cassvar = 8                # Oops mispelled!
    except NameError as err:
        print(err,"\n")
        t.testval("PREVENTED: writing to undeclared class variable",names,True)
    else:
        t.testval("ALLOWED: writing to undeclared class variable ",names,False)


    #Test these only if testing the derived class:
    t.testval("Class is derived, (testing the test):",use_derived,hasattr(x.__class__, "derived_classvar"))
    if (hasattr(x.__class__, "derived_classvar")):  # effectively checks for the derived class
        try:
            x.derived_classvar = 7               # Creates an instance variable!!!
        except NameError as err:
            print(err,"\n")
            t.testval("PREVENTED:Shadowing a DERIVED class variable",names,True)
        else:
            t.testval("ALLOWED:Shadowing a DERIVED class variable ",names,False)
        try:
            x.A_DERIVED_CONST = 7
        except TypeError as err:
            print(err,"\n")
            t.testval("PREVENTED: writing const variable added in derived class",const,True)
        else:
            t.testval("ALLOWED: writing const variable added in derived class ",const,False)

def run_performance_tests(t:TestRunner):
    print("Running performance test, same tests, 5000 times, base class only. Results fluctuate:")
    with contextlib.redirect_stdout(None):
        t0 = time.time()
        for i in range(0, 5000):
            test(const=False, names=False, use_derived=False,t=t)
        t1 = time.time()
        dt = t1-t0
    print("time without checks: ", dt)
    with contextlib.redirect_stdout(None):
        t0 = time.time()
        for i in range(0, 5000):
            test(const=True, names=True, use_derived=False,t=t)
        t1 = time.time()
        dt = t1-t0
    print("time with checks: ", dt)


#    print (x.A_DERIVED_CONST)
#    x.a_derived_var=7

t=TestRunner()
print("\n\n\n********Testing base classs with checks disabled******************\n\n\n")
test(const=False, names=False, use_derived=False,t=t)
print("\n\n\n********Testing base class with checks enabled******************\n\n\n")
test(const=True, names=True, use_derived=False,t=t)

print("\n\n\n********Testing DERIVED classs with checks disabled******************\n\n\n")
test(const=False, names=False, use_derived=True,t=t)
print("\n\n\n********Testing DERIVED class with checks enabled******************\n\n\n")
test(const=True, names=True, use_derived=True,t=t)

t.report()

if any(arg in sys.argv for arg in ("--performance", "-p")):
    run_performance_tests(t=t)
else:
    print("Run with -p or --peroformance to include performance testing")

exit(not t.status())
