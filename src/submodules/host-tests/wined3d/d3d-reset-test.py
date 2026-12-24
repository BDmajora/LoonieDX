# PROJECT:     LiberNT host-native tests
# LICENSE:     GPL-2.0-or-later (https://spdx.org/licenses/GPL-2.0-or-later)
# PURPOSE:     Verify D3D9 implicit-surface lifetime during reset
# COPYRIGHT:   Copyright 2026 LiberNT contributors

import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, required=True)
parser.add_argument('--cxx', required=True)
args = parser.parse_args()

d3d9 = args.root / 'dll/directx/wine/d3d9'
resources = (d3d9 / 'd3d9_resources.cpp').read_text()
device = (d3d9 / 'd3d9_device.cpp').read_text()


def extract_function(source, signature):
    start = source.find(signature)
    if start < 0:
        raise SystemExit(f'missing production function: {signature}')
    opening = source.find('{', start)
    depth = 0
    for end in range(opening, len(source)):
        if source[end] == '{':
            depth += 1
        elif source[end] == '}':
            depth -= 1
            if depth == 0:
                return source[start:end + 1]
    raise SystemExit(f'unclosed production function: {signature}')


surface_methods = '\n\n'.join(extract_function(resources, signature) for signature in (
    'void D3D9Surface::AddIntRef()',
    'void D3D9Surface::ReleaseIntRef()',
    'ULONG STDMETHODCALLTYPE D3D9Surface::AddRef()',
    'ULONG STDMETHODCALLTYPE D3D9Surface::Release()',
    'BOOL D3D9Surface::HasExternalRefs() const',
    'BOOL D3D9Surface::IsDetached() const',
    'void D3D9Surface::Detach()',
))

reset = extract_function(device, 'HRESULT STDMETHODCALLTYPE D3D9Device::Reset(D3DPRESENT_PARAMETERS *pp)')
resize = extract_function(resources, 'HRESULT D3D9SwapChain::Resize(const D3DPRESENT_PARAMETERS &pp)')
checks = (
    ('m_rt[i]->ReleaseIntRef();' in reset, 'Reset releases bound render targets through their internal reference'),
    ('m_ds->ReleaseIntRef();' in reset, 'Reset releases the bound depth surface through its internal reference'),
    (reset.find('m_ctx->OMSetRenderTargets(0, NULL, NULL)') < reset.find('ReleaseIntRef()'),
     'Reset unbinds D3D11 targets before releasing them'),
    ('old_auto_ds->Detach();' in reset, 'Reset detaches a referenced automatic depth surface safely'),
    ('old_backbuffer->Detach();' in resize, 'Resize detaches a referenced backbuffer safely'),
)
failed = False
for passed, message in checks:
    if not passed:
        print(f'FAIL: {message}')
        failed = True
if failed:
    raise SystemExit(1)

fixture = r'''
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <thread>

using LONG = int32_t;
using ULONG = uint32_t;
using BOOL = int;
using BYTE = uint8_t;
using HDC = void *;
using HBITMAP = void *;
using HRESULT = int32_t;

#define STDMETHODCALLTYPE
#define TRUE 1
#define FALSE 0

static LONG InterlockedIncrement(volatile LONG *value)
{
    return __atomic_add_fetch(const_cast<LONG *>(value), 1, __ATOMIC_SEQ_CST);
}

static LONG InterlockedDecrement(volatile LONG *value)
{
    return __atomic_sub_fetch(const_cast<LONG *>(value), 1, __ATOMIC_SEQ_CST);
}

static LONG InterlockedCompareExchange(volatile LONG *value, LONG exchange, LONG comparand)
{
    LONG expected = comparand;
    __atomic_compare_exchange_n(const_cast<LONG *>(value), &expected, exchange, false,
                                __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST);
    return expected;
}

static LONG InterlockedOr(volatile LONG *value, LONG mask)
{
    return __atomic_fetch_or(const_cast<LONG *>(value), mask, __ATOMIC_SEQ_CST);
}

struct IUnknown
{
    virtual ULONG AddRef() = 0;
    virtual ULONG Release() = 0;
    virtual ~IUnknown() = default;
};

struct FakeContainer final : IUnknown
{
    ULONG refs = 1;
    ULONG AddRef() override { return ++refs; }
    ULONG Release() override { return --refs; }
};

struct FakeResource
{
    ULONG releases = 0;
    ULONG Release() { return ++releases; }
};

struct D3D9Device
{
    ULONG refs = 1;
    ULONG AddRef() { return ++refs; }
    ULONG Release() { return --refs; }
};

static std::mutex gate_lock;
static std::condition_variable gate_changed;
static bool pause_gdi = false;
static bool gdi_entered = false;
static bool resume_gdi = false;
static ULONG gdi_cleanup = 0;

static BOOL GdiFlush()
{
    std::unique_lock<std::mutex> lock(gate_lock);
    if (pause_gdi)
    {
        gdi_entered = true;
        gate_changed.notify_all();
        gate_changed.wait(lock, [] { return resume_gdi; });
    }
    return TRUE;
}

static HBITMAP SelectObject(HDC, HBITMAP object) { return object; }
static BOOL DeleteObject(HBITMAP) { ++gdi_cleanup; return TRUE; }
static BOOL DeleteDC(HDC) { ++gdi_cleanup; return TRUE; }

template <typename T>
static void SafeRelease(T *&object)
{
    if (object)
    {
        object->Release();
        object = nullptr;
    }
}

static ULONG destroyed = 0;

struct D3D9Surface
{
    LONG m_ref = 1;
    LONG m_int_ref = 0;
    LONG m_container_ref_state = 0;
    D3D9Device *m_device = nullptr;
    IUnknown *m_container = nullptr;
    FakeResource *m_rtv = nullptr;
    FakeResource *m_dsv = nullptr;
    FakeResource *m_srv = nullptr;
    FakeResource *m_staging = nullptr;
    FakeResource *m_tex = nullptr;
    BOOL m_owns_tex = FALSE;
    BYTE *m_sysmem = nullptr;
    size_t m_sysmem_pitch = 0;
    BOOL m_locked = FALSE;
    BOOL m_cpu_dirty = FALSE;
    BOOL m_gpu_dirty = FALSE;
    HDC m_dc = 0;
    HBITMAP m_dc_bmp = 0;
    HBITMAP m_dc_old_bmp = 0;
    void *m_dc_bits = nullptr;

    explicit D3D9Surface(IUnknown *container) : m_container(container) {}
    ~D3D9Surface() { ++destroyed; }

    void AddIntRef();
    void ReleaseIntRef();
    ULONG AddRef();
    ULONG Release();
    BOOL HasExternalRefs() const;
    BOOL IsDetached() const;
    void Detach();
};
'''

constants = '\n'.join(line for line in resources.splitlines()
                     if line.startswith('static const LONG D3D9_SURFACE_'))

cases = r'''
static int failures;
#define CHECK(test, description) do { \
    if (!(test)) { std::printf("FAIL: %s\\n", description); ++failures; } \
} while (0)

static void ResetCounters()
{
    destroyed = 0;
    gdi_cleanup = 0;
}

static void TestInternalReferenceIsNotPublic()
{
    FakeContainer container;
    auto *surface = new D3D9Surface(&container);
    surface->AddIntRef();
    CHECK(container.refs == 2, "internal reference retains its container");
    CHECK(!surface->HasExternalRefs(), "internal reference is not an external surface reference");
    surface->ReleaseIntRef();
    CHECK(container.refs == 1, "internal reference releases its container");
}

static void TestDetachedSurfaceWithExternalReferences()
{
    ResetCounters();
    FakeContainer container;
    auto *surface = new D3D9Surface(&container);
    FakeResource rtv, dsv, srv, staging, texture;
    surface->m_rtv = &rtv;
    surface->m_dsv = &dsv;
    surface->m_srv = &srv;
    surface->m_staging = &staging;
    surface->m_tex = &texture;
    surface->m_owns_tex = TRUE;
    surface->m_sysmem = (BYTE *)std::malloc(16);

    surface->AddRef();
    surface->AddRef();
    CHECK(surface->HasExternalRefs(), "public references are tracked separately");
    surface->Detach();
    CHECK(surface->IsDetached(), "detached surface is marked before it is retired");
    CHECK(surface->HasExternalRefs(), "detaching preserves outstanding references");
    CHECK(destroyed == 0, "surface stays alive while callers hold references");
    CHECK(!surface->m_tex && !surface->m_rtv && !surface->m_dsv && !surface->m_srv && !surface->m_staging,
          "detaching drops resources that block swapchain resize");
    CHECK(surface->Release() == 2, "first release retains the detached surface");
    CHECK(destroyed == 0, "one remaining reference keeps the surface alive");
    CHECK(surface->Release() == 1, "last release drops the container reference");
    CHECK(destroyed == 1, "last release destroys the retired surface exactly once");
    CHECK(rtv.releases == 1 && dsv.releases == 1 && srv.releases == 1 && staging.releases == 1 && texture.releases == 1,
          "all owned D3D resources are released once");
    CHECK(container.refs == 1, "surface references balance the container references");
}

static void TestDetachAndReleaseInterleave()
{
    ResetCounters();
    FakeContainer container;
    auto *surface = new D3D9Surface(&container);
    surface->m_dc = reinterpret_cast<HDC>(1);
    surface->m_dc_bmp = reinterpret_cast<HBITMAP>(2);
    surface->m_dc_old_bmp = reinterpret_cast<HBITMAP>(3);
    surface->AddRef();

    {
        std::lock_guard<std::mutex> lock(gate_lock);
        pause_gdi = true;
        gdi_entered = false;
        resume_gdi = false;
    }
    std::thread detacher([&] { surface->Detach(); });
    {
        std::unique_lock<std::mutex> lock(gate_lock);
        gate_changed.wait(lock, [] { return gdi_entered; });
    }

    CHECK(surface->Release() == 1, "release during detach drops only the caller reference");
    CHECK(destroyed == 0, "temporary detach reference keeps the object alive during cleanup");
    {
        std::lock_guard<std::mutex> lock(gate_lock);
        resume_gdi = true;
        pause_gdi = false;
    }
    gate_changed.notify_all();
    detacher.join();

    CHECK(destroyed == 1, "detacher retires the object after cleanup completes");
    CHECK(gdi_cleanup == 2, "detach cleans the active DC and bitmap once");
    CHECK(container.refs == 1, "interleaved release balances the container reference");
}

int main()
{
    TestInternalReferenceIsNotPublic();
    TestDetachedSurfaceWithExternalReferences();
    TestDetachAndReleaseInterleave();
    return failures != 0;
}
'''

with tempfile.TemporaryDirectory() as tmp:
    binary = Path(tmp) / 'd3d9-surface-lifetime'
    subprocess.run([args.cxx, '-std=c++17', '-pthread', '-x', 'c++', '-', '-o', binary],
                   input=fixture + '\n' + constants + '\n' + surface_methods + '\n' + cases,
                   text=True, check=True)
    raise SystemExit(subprocess.run([binary]).returncode)
