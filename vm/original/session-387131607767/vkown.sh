#!/bin/bash
# runs the 32-bit loader test on Windows 11 with our own vulkan-1.dll next to it
S=/tmp/claude-1000/s/387131607767/scratchpad/vm; cd ~/libernt; mkdir -p $S/wvko; rm -rf $S/wvkores
cp output-Clang-i386-debug/modules/rostests/apitests/vulkan-1/vulkan-1_apitest.exe $S/vkmo/vulkan-1.dll $S/wvko/; cd $S
{ printf '@echo off\r\nmkdir C:\\p 2>nul\r\ncd /d C:\\p\r\n'
for f in vulkan-1_apitest.exe vulkan-1.dll; do printf 'curl -s -o %s http://10.0.2.2:8471/%s\r\n' $f $f; done
printf 'dir > dir.txt\r\ncurl -s -T dir.txt http://10.0.2.2:8471/dir.txt\r\n'
for t in loader driver_objects; do printf 'vulkan-1_apitest.exe %s > %s.txt 2>&1\r\ncurl -s -T %s.txt http://10.0.2.2:8471/%s.txt\r\n' $t $t $t $t; done
printf 'shutdown /s /t 0\r\n'; } > wvko/run.cmd
T=100 QT=92 timeout 115 ./rw11.sh $PWD/wvko wvkores 2>&1 | grep -i error
tr -d '\r' < wvkores/loader.txt > vk.own; grep -a vulkan wvkores/dir.txt
/usr/bin/grep "Test failed\|exception" vk.own | awk '{print $4}' | sort | uniq -c; /usr/bin/grep "Test failed\|exception" vk.own | cut -c1-260 | head -${N:-40}; tail -2 vk.own; tail -2 wvkores/driver_objects.txt
