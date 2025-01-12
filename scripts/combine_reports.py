#!/bin/env python3
import os
import glob
import xml.etree.ElementTree as ET
import sys


def combine_reports(report_pattern="report-py*.xml", output_file="reports.xml"):
    report_files = glob.glob(report_pattern)

    if not report_files:
        print(f"No report files found matching pattern: {report_pattern}")
        return 1  # Indicate failure

    try:
        testsuites = ET.Element("testsuites")

        for report_file in report_files:
            if not os.path.exists(report_file):
                print(f"Warning: Report file not found: {report_file}")
                continue

            try:
                tree = ET.parse(report_file)
                root = tree.getroot()

                if root.tag == "testsuites":
                    for child in root:
                        testsuites.append(child)
                elif root.tag == "testsuite":
                    testsuites.append(root)
                else:
                    print(
                        f"Warning: Unexpected root element in {report_file}: {root.tag}")
            except ET.ParseError as e:
                print(f"Error parsing XML file {report_file}: {e}")
                return 1

        tree = ET.ElementTree(testsuites)
        tree.write(output_file, encoding="UTF-8", xml_declaration=True)

        print(f"Reports combined successfully into {output_file}")
        return 0  # Success

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return 1  # Failure


if __name__ == "__main__":
    report_pattern = "report-py*.xml"  # Default pattern
    output_file = "reports.xml"

    if len(sys.argv) > 1:
        if sys.argv[1] == "-o":
            if len(sys.argv) > 2:
                output_file = sys.argv[2]
            else:
                print("Error: -o option requires an output file name.")
                sys.exit(1)
        else:
            report_pattern = sys.argv[1]  # first arg is the pattern
            if len(sys.argv) > 3 and sys.argv[2] == "-o":
                if len(sys.argv) > 3:
                    output_file = sys.argv[3]
                else:
                    print("Error: -o option requires an output file name.")
                    sys.exit(1)

    exit_code = combine_reports(report_pattern, output_file)
    sys.exit(exit_code)
