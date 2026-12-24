# trace9.sh: builds an instrumented i386 d3d9.dll into dbg9 and puts the source and objects back
cd ~/libernt; H=dll/directx/reactx/d3d9/hardware.cpp; cp $H $S/hardware.keep
python3 - <<'E'
h='dll/directx/reactx/d3d9/hardware.cpp'; s=open(h).read()
a="    VOID* Slot;\n\n    if (Batch == nullptr)\n        return FALSE;\n    Slot = Batch->Record(Call, Size);"; assert a in s
s=s.replace(a,"    VOID* Slot;\n    { const DWORD* A = static_cast<const DWORD*>(Args); D9Trace(L\"TMPDBG call %u: %lx %lx %lx %lx\", (UINT)Call, A[0], Size > 4 ? A[1] : 0, Size > 8 ? A[2] : 0, Size > 12 ? A[3] : 0); }\n\n    if (Batch == nullptr)\n        return FALSE;\n    Slot = Batch->Record(Call, Size);",1)
i=s.index("D9Device::DdiShaderConstants("); j=s.index("\n{\n",i)+3
s=s[:j]+"    if (Call == D9BatchCall::VertexShaderConst) for (UINT R = 0; R < Count; R++) { const FLOAT* F = static_cast<const FLOAT*>(Data) + R * 4; if (F[0] != 0 || F[1] != 0 || F[2] != 0 || F[3] != 0) D9Trace(L\"TMPDBG   c%u = %d %d %d %d\", Register + R, (int)(F[0] * 1000), (int)(F[1] * 1000), (int)(F[2] * 1000), (int)(F[3] * 1000)); }\n"+s[j:]
s=s[:j]+"    { const FLOAT* F = static_cast<const FLOAT*>(Data); const DWORD* A = static_cast<const DWORD*>(Data); D9Trace(L\"TMPDBG consts %u: start %u count %u: %lx %d %d %d %d\", (UINT)Call, Register, Count, A ? A[0] : 0, Size >= 16 ? (int)(F[0] * 1000) : 0, Size >= 16 ? (int)(F[1] * 1000) : 0, Size >= 16 ? (int)(F[2] * 1000) : 0, Size >= 16 ? (int)(F[3] * 1000) : 0); }\n"+s[j:]
open(h,'w').write(s)
E
(cd output-Clang-i386-debug; CCACHE_DISABLE=1 ninja dll/directx/reactx/d3d9/d3d9.dll 2>&1 | grep -E "error:|FAILED" | cut -c1-200 | head); mkdir -p $S/trc; cp output-Clang-i386-debug/dll/directx/reactx/d3d9/d3d9.dll $S/trc/
cat $S/hardware.keep > $H
