#!/bin/bash

# Define the list of packages to check for drift
declare -A packages=(
    ["Ubuntu"]="mid-release"
    ["OpenSSH"]="10.2"
    ["dnsmasq"]="CVE"
)

# Function to check package versions
check_package_version() {
    local package_name=$1
    local expected_version=$2
    local current_version=$(dpkg-query -W -f='${Version}' $package_name 2>/dev/null)

    if [ "$current_version" == "$expected_version" ]; then
        echo "PASS: $package_name version is up-to-date."
    else
        echo "FAIL: $package_name version is outdated. Expected $expected_version, got $current_version."
    fi
}

# Main script execution
for package in "${!packages[@]}"; do
    check_package_version $package ${packages[$package]}
done

# Output the results
echo "Dependency package drift audit completed."
