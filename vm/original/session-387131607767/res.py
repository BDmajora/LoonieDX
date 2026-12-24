import subprocess,re,os,sys
T,W=sys.argv[1:]
def show(ref): return subprocess.run(['git','show',ref],capture_output=True,check=True).stdout.decode('utf-8','surrogateescape')
R=re.compile(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',re.S)
def res(f,*how):
    s=show(T+':'+f); n=[0]
    def sub(m):
        h=how[min(n[0],len(how)-1)]; n[0]+=1
        return {'m':m[1],'u':m[2],'mu':m[1]+m[2]}.get(h,h)
    s=R.sub(sub,s); assert '<<<<<<<' not in s,f; assert n[0]>=1,(f,n[0]); return s
def put(f,s):
    p=os.path.join(W,'r',f); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',errors='surrogateescape',newline='').write(s)
def one(s,a,b): assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
D='drivers/directx/dxgkrnl/'
put('base/system/dwm/dwm.c',res('base/system/dwm/dwm.c','m'))
put('dll/directx/wine/d3d11/native.cpp',res('dll/directx/wine/d3d11/native.cpp','u'))
s=res(D+'d3dkmt.c','m')
s=one(s,'''    if (Adapter->MiniportContext != NULL &&
        Adapter->MiniportContext->IsBasicDisplayFallback)
    {
        /* Basic Display names the software render adapter's driver. */
        PDXGKRNL_ADAPTER Render = DxgkReferenceBasicRender(&Adapter->AdapterLuid);
        NTSTATUS''','''    if (DxgkpIsDisplayOnlyAdapter(Adapter))
    {
        /* Basic Display names the software render adapter's driver. */
        PDXGKRNL_ADAPTER Render = DxgkReferenceBasicRender(&Adapter->AdapterLuid);
        NTSTATUS''')
s=one(s,'''    if (Adapter->MiniportContext != NULL &&
        Adapter->MiniportContext->IsDisplayOnlyDriver)
    {
        /* TODO: report the paired render adapter's user-mode driver once devices created on a display-only adapter run on that render adapter */
        return STATUS_OBJECT_NAME_NOT_FOUND;
    }
    return DxgkpQueryUmd''','    return DxgkpQueryUmd')
f='''static BOOLEAN
DxgkpIsDisplayOnlyAdapter(
    _In_ PDXGKRNL_ADAPTER Adapter)
{
    ASSERT(Adapter != NULL);
    return Adapter->MiniportContext != NULL &&
           (Adapter->MiniportContext->IsBasicDisplayFallback || Adapter->MiniportContext->IsDisplayOnlyDriver);
}

'''
s=one(s,f,''); i=s.index('DxgkpQueryReportedUmdDriverName('); i=s.rindex('static NTSTATUS',0,i); s=s[:i]+f+s[i:]
put(D+'d3dkmt.c',s)
s=res(D+'paging.c','''    Node = DxgkpPagingNode(Adapter, 0);
    ASSERT(Node < DXGK_MAX_TRACKED_NODES);
    if (Node >= Adapter->NodeCount || Node >= DXGK_MAX_TRACKED_NODES)
        return FALSE;
    Completed = (ULONG)InterlockedCompareExchange((volatile LONG *)&Adapter->NodeLastCompletedFenceId[Node], 0, 0);
    Terminal = (ULONG)InterlockedCompareExchange((volatile LONG *)&Adapter->NodeLastTerminalFenceId[Node], 0, 0);
    return (Completed != 0 && (LONG)(Completed - PagingFenceId) >= 0) ||
           (Terminal != 0 && (LONG)(Terminal - PagingFenceId) >= 0);
''')
s=one(s,'    ULONG Node;\n    ULONG Completed;\n    ULONG Terminal;\n    ULONG Node;\n','    ULONG Completed;\n    ULONG Terminal;\n    ULONG Node;\n'); put(D+'paging.c',s)
s=res(D+'present.c','''    Mode = DxgkpFlipMode(Adapter, Queue->VidPnSourceId);
    Status = DxgkpReopenMmioQueue(Adapter, Queue, Entry->CompositorGeneration);
''','''        DxgkpRecordFlipFailure(Queue, Status, ModeSetGeneration, Entry->CompositorGeneration, &Displaced, DisplacedOverlays);
        CompletionStatus = DxgkpFlipRefused(Queue, Entry, Status) ? STATUS_GRAPHICS_PRESENT_OCCLUDED : Status;
        DxgkDeviceCompletePresent(Entry->Device, Entry->DeviceWork, CompletionStatus);
''')
s=one(s,'''    _In_ LONG64 ModeSetGeneration,
    _Out_ PDXGKVMM_ALLOCATION *Released,''','''    _In_ LONG64 ModeSetGeneration,
    _In_ ULONG64 Claim,
    _Out_ PDXGKVMM_ALLOCATION *Released,''')
s=one(s,'''        DxgkFlipCoreRecordFault(&Queue->MmioFault, Status, ModeSetGeneration);
        return;''','''        DxgkFlipCoreRecordFault(&Queue->MmioFault, Status, ModeSetGeneration);
        Queue->MmioFaultClaim = Claim;
        return;'''); put(D+'present.c',s)
put(D+'vidsch.c',res(D+'vidsch.c','mu'))
put('drivers/filesystems/ntfs_new/fileinfo.c',res('drivers/filesystems/ntfs_new/fileinfo.c','u'))
put('modules/rostests/apitests/cmdutils/attrib.c',res('modules/rostests/apitests/cmdutils/attrib.c','u'))
A='modules/rostests/apitests/d3d9/'
s=res(A+'CMakeLists.txt','m'); s=one(s,'debug_exports.c','debug_exports.c dxgi_identity.c'); put(A+'CMakeLists.txt',s)
s=res(A+'testlist.c','m'); s=s.replace('extern void func_exmodes','extern void func_dxgi_identity(void);\nextern void func_exmodes',1).replace('    { "exmodes"','    { "dxgi_identity", func_dxgi_identity },\n    { "exmodes"',1); assert s.count('dxgi_identity')==3; put(A+'testlist.c',s)
put(A+'adapter_identity.c',show('upstream/master:'+A+'adapter_identity.c'))
put(A+'dxgi_identity.c',open(A+'adapter_identity.c').read().replace('START_TEST(adapter_identity)','START_TEST(dxgi_identity)'))
put('modules/rostests/apitests/ntdll/CMakeLists.txt',res('modules/rostests/apitests/ntdll/CMakeLists.txt','mu'))
put('ntos/mm/include/mm.h',res('ntos/mm/include/mm.h','mu'))
put('sdk/cmake/compat_runtime_targets.cmake',res('sdk/cmake/compat_runtime_targets.cmake','mu'))
put('submodules/host-tests/CMakeLists.txt',res('submodules/host-tests/CMakeLists.txt','mu'))
put('submodules/host-tests/dxgkrnl/t_failed_aperture_map.c',res('submodules/host-tests/dxgkrnl/t_failed_aperture_map.c','u'))
put('submodules/host-tests/ke/t_kd_unanswered_prompt.c',show('upstream/master:submodules/host-tests/ke/t_kd_unanswered_prompt.c'))
