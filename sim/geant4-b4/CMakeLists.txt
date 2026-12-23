cmake_minimum_required(VERSION 3.21)
project(geant4_bench_b4 CXX)

find_package(Geant4 REQUIRED ui_all vis_all)

# DT_RPATH rather than DT_RUNPATH, so that Geant4's own dependencies resolve to the same variant.
add_link_options(-Wl,--disable-new-dtags)

file(GLOB b4a_sources CONFIGURE_DEPENDS b4a/src/*.cc)
add_executable(exampleB4a b4a/exampleB4a.cc ${b4a_sources})
target_include_directories(exampleB4a PRIVATE b4a/include)
target_link_libraries(exampleB4a PRIVATE ${Geant4_LIBRARIES})

add_executable(raybox_micro raybox/raybox_micro.cc)
target_link_libraries(raybox_micro PRIVATE ${Geant4_LIBRARIES})
