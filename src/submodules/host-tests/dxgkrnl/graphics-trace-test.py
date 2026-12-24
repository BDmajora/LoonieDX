# PROJECT:     LiberNT host-native tests
# LICENSE:     GPL-2.0-or-later (https://spdx.org/licenses/GPL-2.0-or-later)
# PURPOSE:     Check the graphics tracing switch against the driver target's compiler definitions
# COPYRIGHT:   Copyright 2026 LiberNT contributors

from pathlib import Path
import subprocess
import sys
import tempfile

driver = Path(sys.argv[1]).resolve() / 'drivers/directx/dxgkrnl'
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    (root / 'CMakeLists.txt').write_text(r"""
cmake_minimum_required(VERSION 3.16)
project(trace_test C)
foreach(op spec2def set_module_type add_importlibs add_pch add_cd_file add_registry_inf)
    function(${op})
    endfunction()
endforeach()
add_subdirectory("${DRIVER}" driver)
get_target_property(defs dxgkrnl COMPILE_DEFINITIONS)
file(WRITE "${CMAKE_BINARY_DIR}/defs" "${defs}")
set_target_properties(dxgkrnl PROPERTIES SOURCES "${CMAKE_SOURCE_DIR}/dummy.c" LINKER_LANGUAGE C)
""")
    (root / 'dummy.c').touch()
    for value in (None, 'ON', 'OFF'):
        opts = ['-DDXGKRNL_DEBUG_TRACE=' + value] if value else []
        subprocess.run(['cmake', '-S', root, '-B', root / 'build', '-DDRIVER=' + str(driver), *opts], check=True)
        defs = (root / 'build/defs').read_text().split(';')
        if ('DXGKRNL_DEBUG_TRACE=1' in defs) != (value == 'ON'):
            sys.exit(f'Trace switch {value} produced {defs}')

with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    display = (driver / 'display.c').read_text()
    start = display.index('static NTSTATUS\nNTAPI\nDxgkpDisplayCreate(')
    end = display.index('\n}', display.index('DxgkpDisplayClose(', start)) + 2
    fixture = r'''
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#define _In_
#define NTAPI
#define STATUS_SUCCESS 0
#define STATUS_DELETE_PENDING (-1)
#define UNREFERENCED_PARAMETER(p) (void)(p)
#define InterlockedCompareExchange(p,n,c) (*(p))
#define DxgkpDisplayBridgeFromDevice(d) (d)
#define IoCompleteRequest(i,n) (++completed)
#define DXGKRNL_TRACE(...) (++traces)
#define DXGKRNL_VERBOSE(...) (++verbose)
typedef int NTSTATUS;
typedef struct { int RemovePending; } BRIDGE, *PDEVICE_OBJECT, *PDXGKP_DISPLAY_BRIDGE;
typedef struct { struct { int Status, Information; } IoStatus; } IRP, *PIRP;
static int completed, traces, verbose;
''' + display[start:end] + r'''
int main(void)
{
    BRIDGE bridge = {0};
    IRP irp;
    NTSTATUS status;
    for (int i = 0; i < 1000; ++i)
    {
        status = DxgkpDisplayCreate(&bridge, &irp);
        assert(status == STATUS_SUCCESS);
        status = DxgkpDisplayClose(&bridge, &irp);
        assert(status == STATUS_SUCCESS);
    }
    bridge.RemovePending = 1;
    status = DxgkpDisplayCreate(&bridge, &irp);
    assert(status == STATUS_DELETE_PENDING);
    assert(irp.IoStatus.Status == STATUS_DELETE_PENDING && !irp.IoStatus.Information);
    assert(completed == 2001);
    printf("display open/close traces=%d verbose=%d\n", traces, verbose);
    return traces != 0 || verbose != 2000;
}
'''
    subprocess.run(['cc', '-std=c11', '-x', 'c', '-', '-o', path / 'trace'], input=fixture, text=True, check=True)
    subprocess.run([path / 'trace'], check=True)

    # Build the real callback site without relying on private kernel exports.
    # Fake time advances only inside the call. A failure must propagate too.
    start = display.index('        if (!DxgkAcquireKmdCall(Adapter))', display.index('TimingArgs.pSetTimingPathInfo = TimingPaths;'))
    end = display.index('        DxgkReleaseKmdCall(Adapter);', start)
    timing = r'''
#include <assert.h>
#include <stdio.h>
#define _SEH2_TRY if (1)
#define _SEH2_EXCEPT(x) else
#define _SEH2_GetExceptionCode() (-2)
#define _SEH2_END
#define DXGKRNL_ERR(...) ((void)0)
#define DXGKRNL_TRACE(format,elapsed,status) Record(elapsed,status)
#define DxgkAcquireKmdCall(a) 1
#define STATUS_DELETE_PENDING (-3)
typedef unsigned long long ULONGLONG;
static int result, logged;
static ULONGLONG now;
static ULONGLONG KeQueryInterruptTime(void) { return now; }
static void Record(ULONGLONG elapsed, int status)
{
    assert(elapsed == 298275321 && status == result);
    ++logged;
}
static int SetTimingsCallback(void *context, int *args)
{
    now += 298275321;
    return result;
}
static int Run(void)
{
    struct { void *MiniportDeviceContext; } adapter = {0}, *Adapter = &adapter;
    int Status, TimingArgs;
''' + display[start:end] + r'''
Cleanup:
    return Status;
}
int main(void)
{
    for (result = -1; result <= 0; ++result)
    {
        int status = Run();
        assert(status == result);
    }
    assert(logged == 2 * DXGKRNL_DEBUG_TRACE);
}
'''
    for trace in (0, 1):
        subprocess.run(['cc', '-std=c11', '-Werror=implicit-function-declaration',
                        '-DDXGKRNL_DEBUG_TRACE=' + str(trace), '-x', 'c', '-', '-o', path / 'timing'],
                       input=timing, text=True, check=True)
        subprocess.run([path / 'timing'], check=True)
