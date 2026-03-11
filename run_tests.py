#!/bin/env python3
#run_tests.py Copyright D. Leonard 2025.
# MIT
"""
Runs test over multiple python versions in conda envs (not pyenv)
And installs all python versions as needed.

use --rebuild to delete and rebuild the envs.
CAREFUL if you've re-used those for other work!!

"""


from scripts.combine_reports import combine_reports
from dsleonard_qx import *
import xml.etree.ElementTree as ET
import glob
import subprocess
import os
import sys
import json
import shutil
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Define the Python versions to test
PYTHON_VERSIONS = ["3.8", "3.10", "3.12"]
TEST_SCRIPT="test/testclass.py"   # script to test
OUT_PATH="report.xml"             # Location where script produces its JUnit xml
TEST_ARGS=[]    #list of args to pass to TEST_SCRIPT

##Debugging level controls:
#Don't do the real work, but maybe env setup, etc.
PRTND_BUSINESS = False   # change, don't comment.

#Don't do the logistics, env setup, etc.
PRTND_LOGISTICS = False

#Set extra debugging verbosity
#qx.verbosity_thresholds(verbose_thrsh=qx.TRACE, echo_thrsh=qx.TRACE)
#qx.defaults(out_lvl=qx.DEBUG,echo_lvl=qx.INFO)

debug_mode = os.getenv('DEBUG', 'false')
if debug_mode.lower() == 'true':
    print("Debug mode enabled")
    qx.verbosity_thresholds(verbose_thrsh=qx.TRACE, echo_thrsh=qx.TRACE)


def main(*shell_args):
    status=script_runner(TEST_SCRIPT,*shell_args)
    # Combine reports.
    if not PRTND_BUSINESS:
        report_files = glob.glob("report-py*.xml")
        if report_files:
            exit_code = combine_reports(
                report_pattern="report-py*.xml", output_file="reports.xml")
            if exit_code != 0:
                error("Combining reports failed.")
        else:
            msg("No report files found to combine.")
    return status


def script_runner(*shell_args):
    status = 0
    rebuild = "rebuild" in shell_args or "--rebuild" in shell_args
    shell_args = [arg for arg in shell_args if arg not in ["rebuild", "--rebuild"]]

    # Run tests in all python versions
    envs = []
    for python_version in PYTHON_VERSIONS:
        envs.append(CondaEnv(python_version))

    #prompt for unlock
    if rebuild:
        CondaEnv.batch_unlock_delete(envs)

    for env in envs:
        if rebuild:
            env.remove()
        env.build()
        status += run_script(env,TEST_SCRIPT,OUT_PATH, *shell_args,*TEST_ARGS)

    if not status:
        msg("All tests passsed")
    else:
        msg("Some test(s)  FAILED")
    return status



def run_script(env, test_script, out_path, *args):
    dbg(env.name)
    # install the package
    env.cmd(["pip", "install", "-e", "."], err_lvl=qx.INFO, pretend=PRTND_LOGISTICS)
    env.cmd("conda info --envs | grep '*'", out_lvl=qx.DEBUG, pretend = False)
    env.cmd("pwd",out_lvl=qx.DEBUG)
    retval = env.cmd(["python", os.path.normpath(test_script)] + list(args),out_lvl=qx.INFO,
                pretend=PRTND_BUSINESS).returncode

    if not PRTND_BUSINESS:
        report_file = os.path.normpath(out_path)
        new_report_name = f"report-py{env.name.replace('.', '')}.xml"
        os.rename(report_file, new_report_name)

    return retval

class CondaEnv:

    python_version = property(lambda self: self._python_version)
    name = property(lambda self: self._name)
    path = property(lambda self: self._path)
    python_executable = property(lambda self: self._python_executable)

    def __init__(self, python_version):
        self._python_version = python_version
        self._name = f"nox_py{python_version.replace('.', '')}"
        self._conda_envs_path = json.loads(subprocess.run(
            ["conda", "info", "--json"], capture_output=True, text=True, check=True
        ).stdout).get('envs_dirs')[0]
        self._path = os.path.join(self._conda_envs_path, self._name)
        self._python_executable = os.path.join(
            self._path, "bin", "python") if sys.platform != "win32" else os.path.join(self.path, "python.exe")
        self._deletion_lock=True; # born protected, can create, but not delete.

        msg("Initializing conda environment setup...")

        _base_pass = True
        try:
            _result = qx(['conda', 'info', '--json'],out_lvl=qx.TRACE,err_lvl=qx.INFO).stdout
            _conda_prefix = json.loads(_result).get('conda_prefix', None)
            msg(f"Found conda setup script at:  {_conda_prefix}")
        except Exception as e:
            msg(f"Caught exception {e}")
            _base_pass = False

        if _base_pass:
            self._conda_script = os.path.join(_conda_prefix, 'etc', 'profile.d', 'conda.sh')
            _base_pass = os.path.exists(self._conda_script)

        if not _base_pass:
            error("Could not find conda setup script.  Exiting\n")
            exit(1)

        msg(f"conda init completed.")

    def cmd(self,cmd,**kwargs):
        """ Run commands in activated conda env
        """
        setup = f". {self._conda_script} && conda activate {self._name}"
        if kwargs.get("shell",True)==False:
            error("Cannot run conda commands with shell=False")
            exit(1)
        if type(cmd) is not list:
            full_cmd=setup+" && "+cmd
        else:
            full_cmd=setup+" && "+" ".join(cmd)
        return qx(full_cmd, **kwargs)

    @staticmethod
    def batch_unlock_delete(envs):
        """ Static method to unlock all environments in the list """
        print("WARNING:  The following environments will be deleted:\n")
        for env in envs:
            print(env.name)
        confirm = input("Are you sure you want to proceed?  (y/n): ")
        for env in envs:
            if confirm.lower() != "y":
                    msg(f"Skipping removal of environment {env.name}.",)
            else:
                env._deletion_lock = False


    def remove(self):
        if os.path.exists(self._path):
            if self._deletion_lock:
                msg(f"Skipping rebuild for {self._name}.  Locked for deletion.")
                return
            else:
                    print(f"Removing existing environment {self._name}...")
                    shutil.rmtree(self._path, ignore_errors=True)
                    try:
                        qx(["conda", "env", "remove", "-n", self._name],
                            pretend=PRTND_LOGISTICS)
                    except subprocess.CalledProcessError as e:
                        warn(f"Warning: conda env remove failed: {e}")
                        print(e.stderr)

    def build(self):
        # Create the environment (only if it doesn't exist or is broken, or if rebuild is True)
        if not os.path.exists(self._path):
            print(f"Creating environment {self._name} with Conda...")
            try:
                qx(f"conda create -y -n {self._name} python={
                self._python_version}", err_lvl=qx.INFO,pretend=PRTND_LOGISTICS )

            except subprocess.CalledProcessError as e:
                error(f"Error creating environment: {e}")
                print(e.stderr)
                raise



if __name__ == "__main__":
    status = main(*sys.argv)
    sys.exit(status)
