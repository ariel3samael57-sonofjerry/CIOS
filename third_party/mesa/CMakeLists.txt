cmake_minimum_required(VERSION 3.10)
project(Mesa)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(PkgConfig REQUIRED)
pkg_check_modules(Pthreads REQUIRED pthread)

add_subdirectory(src)

install(TARGETS mesa DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)
