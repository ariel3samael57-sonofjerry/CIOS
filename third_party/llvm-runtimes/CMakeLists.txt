cmake_minimum_required(VERSION 3.10)

project(LLVMRuntimes)

add_subdirectory(libcxx)
add_subdirectory(libcxxabi)
add_subdirectory(libunwind)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(CMAKE_SYSTEM_PROCESSOR STREQUAL "x86_64")
    set(TARGET_ARCH "x86_64")
elseif(CMAKE_SYSTEM_PROCESSOR STREQUAL "aarch64")
    set(TARGET_ARCH "aarch64")
elseif(CMAKE_SYSTEM_PROCESSOR STREQUAL "riscv64")
    set(TARGET_ARCH "riscv64")
endif()

set(CMAKE_BUILD_TYPE Release)
