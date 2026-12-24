# These runtimes implement the device callbacks themselves, up to the WDDM 3.2 UMD interface they offer the driver
remove_definitions(-DD3D_UMD_INTERFACE_VERSION=${REACTOS_WDDM_EFFECTIVE_UMD_INTERFACE_VERSION})
add_definitions(-DD3D_UMD_INTERFACE_VERSION=${REACTOS_WDDM_TARGET_UMD_INTERFACE_VERSION})

add_subdirectory(common)
add_subdirectory(d3d9)
add_subdirectory(d3d8)
