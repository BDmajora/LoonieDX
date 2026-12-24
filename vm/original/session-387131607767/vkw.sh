#!/bin/bash
# builds the Vulkan apitest and runs it on Windows 11
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd ~/libernt
CCACHE_DISABLE=1 nice ninja -k 0 -C output-Clang-i386-debug vulkan-1_apitest 2>&1 | /usr/bin/grep -E "error|warning:|FAILED" | /usr/bin/grep -v "clang.*--target" && exit 1
rm -rf $S/wvkres; cp output-Clang-i386-debug/modules/rostests/apitests/vulkan-1/vulkan-1_apitest.exe $S/wvk/; cd $S
T=100 timeout 115 ./w11a.sh wvk "vulkan-1_apitest.exe loader" "vulkan-1_apitest.exe driver_objects"
tr -d '\r' < wvkres/vulkan-1_apitest_loader.txt > vk.w11
