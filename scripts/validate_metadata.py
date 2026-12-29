#!/usr/bin/python3
import os
import sys
import re

def hasVersion(filePath, pattern):
    with open(filePath, "r") as f:
        return any(re.search(pattern, line) for line in f)


def validateFile(filePath, pattern, expectedValue):
    isValid = False
    with open(filePath, "r") as f:
        for line in f:
            match = re.search(pattern, line)
            if match:
                value = match.group(1)
                isValid = (value == expectedValue)
                break
    if isValid == False:
        print(f"Failed validation. Please update library version in {filePath}")
    return isValid


if __name__ == "__main__":
    COMMIT_VERSION = sys.argv[1].strip(" \n\r[]")
    REPO_DIR = sys.argv[2]

    print(f"{COMMIT_VERSION=:}")
    print(f"{REPO_DIR=:}")

    # first validate commit version itself
    match = re.search(r"^(\d+\.\d+\.\d+)$", COMMIT_VERSION)
    if match is None:
        print(f"ERROR: invalid commit version format. Expected a.b.c, but got '{COMMIT_VERSION}'")
        exit(1)

    results = []
    # results.append( validateFile(f"{REPO_DIR}/README.md", r"changelog-v(\d+\.\d+\.\d+)-", COMMIT_VERSION) )
    results.append( validateFile(f"{REPO_DIR}/CHANGELOG.md", r"## \[(\d+\.\d+\.\d+)\] - ", COMMIT_VERSION) )
    results.append( validateFile(f"{REPO_DIR}/CMakeLists.txt", r"set\(PROJECT_VERSION +\"(\d+\.\d+\.\d+)\"\)", COMMIT_VERSION) )

    # Conan recipe is optional: only projects which ship a conanfile.py are checked.
    # A recipe is also allowed to not hardcode the version (e.g. it reads it from CMakeLists.txt in set_version()).
    # In that case there is nothing to validate.
    CONAN_VERSION_PATTERN = r"^\s*version\s*=\s*[\"'](\d+\.\d+\.\d+)[\"']"
    if os.path.isfile(f"{REPO_DIR}/conanfile.py"):
        if hasVersion(f"{REPO_DIR}/conanfile.py", CONAN_VERSION_PATTERN):
            results.append( validateFile(f"{REPO_DIR}/conanfile.py", CONAN_VERSION_PATTERN, COMMIT_VERSION) )
        else:
            print("conanfile.py does not define a hardcoded version. Skipping.")

    if False in results:
        exit(2)
        