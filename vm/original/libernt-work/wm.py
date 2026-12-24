f='waveform.c'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
def region(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
r('#include "endpointvolume.h"\n','#include "endpointvolume.h"\n')
r('    IAudioStreamVolume *volume;\n\n    WAVEFORMATEX','\n    WAVEFORMATEX')
s=s.replace('    IAudioClock *clock;\n\n\n','    IAudioClock *clock;\n\n')
r('''    ISimpleAudioVolume *volume;
#ifdef __LIBERNT__
    IAudioEndpointVolume *endpoint_volume;
#endif

    GUID session;
''','''    /* playback controls the session of the process, recording the endpoint */
    ISimpleAudioVolume *session_volume;
    IChannelAudioVolume *session_channels;
    IAudioEndpointVolume *endpoint_volume;
    DWORD src_component;
''')
r('''        if(mmdevice->volume)
            ISimpleAudioVolume_Release(mmdevice->volume);
#ifdef __LIBERNT__
        if(mmdevice->endpoint_volume)
            IAudioEndpointVolume_Release(mmdevice->endpoint_volume);
#endif
''','''        WINMM_ReleaseVolume(mmdevice);
''',2)
r('void WINMM_DeleteWaveform(void)\n','''static void WINMM_ReleaseVolume(WINMM_MMDevice *mmdevice)
{
    if(mmdevice->session_volume)
        ISimpleAudioVolume_Release(mmdevice->session_volume);
    if(mmdevice->session_channels)
        IChannelAudioVolume_Release(mmdevice->session_channels);
    if(mmdevice->endpoint_volume)
        IAudioEndpointVolume_Release(mmdevice->endpoint_volume);
    mmdevice->session_volume = NULL;
    mmdevice->session_channels = NULL;
    mmdevice->endpoint_volume = NULL;
}

void WINMM_DeleteWaveform(void)
''')
r('    CoCreateGuid(&dev->session);\n\n','')
r('&device->parent->session)','NULL)',2)
r('''    hr = IAudioClient_GetService(device->client, &IID_IAudioStreamVolume,
            (void**)&device->volume);
    if(FAILED(hr)){
        ERR("GetService failed: %08lx\\n", hr);
        goto error;
    }

''','')
r('''    if(device->volume){
        IAudioStreamVolume_Release(device->volume);
        device->volume = NULL;
    }
''','')
r('''    IAudioStreamVolume_Release(device->volume);
    device->volume = NULL;

''','')
r('''        dev->out_caps.wMid = 0xFF;
        dev->out_caps.wPid = 0xFF;
        dev->out_caps.vDriverVersion = 0x00010001;
''','''        dev->out_caps.wMid = MM_MICROSOFT;
        dev->out_caps.wPid = 0xFFFF;
        dev->out_caps.vDriverVersion = 0;
''')
r('''        dev->in_caps.wMid = 0xFF;
        dev->in_caps.wPid = 0xFF;
        dev->in_caps.vDriverVersion = 0x00010001;
''','''        dev->in_caps.wMid = MM_MICROSOFT;
        dev->in_caps.wPid = 0xFFFF;
        dev->in_caps.vDriverVersion = 0;
''')
r('''        mapper_caps.wMid = 0xFF;
        mapper_caps.wPid = 0xFF;
        mapper_caps.vDriverVersion = 0x00010001;
        mapper_caps.dwFormats = 0xFFFFFFFF;
''','''        mapper_caps.wMid = MM_MICROSOFT;
        mapper_caps.wPid = MM_WAVE_MAPPER;
        mapper_caps.vDriverVersion = 0x0500;
        mapper_caps.dwFormats = 0x000FFFFF;
''',2)
r('''    caps.wMid = 0xFF;
    caps.wPid = 0xFF;
    caps.vDriverVersion = 0x00010001;
    caps.fdwSupport = 0;
''','''    caps.wMid = MM_MICROSOFT;
    caps.wPid = 0xFFFF;
    caps.vDriverVersion = 0;
    caps.fdwSupport = 0;
''')
r('''typedef struct _WINMM_QueryInterfaceInfo {''','''typedef struct _WINMM_VolumeInfo {
    WINMM_MMDevice *mmdevice;
    DWORD levels[2];
} WINMM_VolumeInfo;

typedef struct _WINMM_QueryInterfaceInfo {''')
r('''    case DRV_QUERYDEVICEINTERFACESIZE:
    case DRV_QUERYDEVICEINTERFACE:
        return DRV_Q''','''    case WODM_GETVOLUME:
        return WOD_Volume((WINMM_VolumeInfo*)wparam, FALSE);
    case WODM_SETVOLUME:
        return WOD_Volume((WINMM_VolumeInfo*)wparam, TRUE);
    case DRV_QUERYDEVICEINTERFACESIZE:
    case DRV_QUERYDEVICEINTERFACE:
        return DRV_Q''')
region('static MMRESULT WINMM_SetupMMDeviceVolume(','static LRESULT DRV_QueryDeviceInterface(','''static HRESULT WINMM_ActivateSessionVolume(WINMM_MMDevice *mmdevice, IMMDevice *device)
{
    IAudioSessionManager *sesman;
    HRESULT hr;

    hr = IMMDevice_Activate(device, &IID_IAudioSessionManager,
            CLSCTX_INPROC_SERVER, NULL, (void**)&sesman);
    if(FAILED(hr))
        return hr;

    hr = IAudioSessionManager_GetSimpleAudioVolume(sesman, NULL, FALSE,
            &mmdevice->session_volume);
    IAudioSessionManager_Release(sesman);
    if(SUCCEEDED(hr))
        hr = ISimpleAudioVolume_QueryInterface(mmdevice->session_volume,
                &IID_IChannelAudioVolume, (void**)&mmdevice->session_channels);
    return hr;
}

/* call with the device locked, on the devices thread */
static MMRESULT WINMM_SetupMMDeviceVolume(WINMM_MMDevice *mmdevice)
{
    IMMDevice *device;
    HRESULT hr;

    if(mmdevice->session_channels || mmdevice->endpoint_volume)
        return MMSYSERR_NOERROR;

    hr = IMMDeviceEnumerator_GetDevice(g_devenum, mmdevice->dev_id, &device);
    if(SUCCEEDED(hr)){
        if(mmdevice->dataflow == eRender)
            hr = WINMM_ActivateSessionVolume(mmdevice, device);
        else
            hr = IMMDevice_Activate(device, &IID_IAudioEndpointVolume,
                    CLSCTX_INPROC_SERVER, NULL, (void**)&mmdevice->endpoint_volume);
        IMMDevice_Release(device);
    }
    if(FAILED(hr)){
        WARN("The volume of %s is unavailable: %08lx\\n", wine_dbgstr_w(mmdevice->dev_id), hr);
        WINMM_ReleaseVolume(mmdevice);
        return MMSYSERR_ERROR;
    }

    return MMSYSERR_NOERROR;
}

static DWORD WINMM_LevelFromScalar(double scalar)
{
    /* the margin absorbs the rounding of a level that was stored as a float */
    double level = scalar * 65535.0 + 0.02;

    return level <= 0.0 ? 0 : level >= 65535.0 ? 65535 : (DWORD)level;
}

static HRESULT WINMM_GetChannelCount(WINMM_MMDevice *mmdevice, UINT32 *count)
{
    if(mmdevice->dataflow == eRender)
        return IChannelAudioVolume_GetChannelCount(mmdevice->session_channels, count);
    return IAudioEndpointVolume_GetChannelCount(mmdevice->endpoint_volume, count);
}

static HRESULT WINMM_GetLevels(WINMM_MMDevice *mmdevice, DWORD levels[2])
{
    float master = 1.0f, scalar;
    UINT32 count, i;
    HRESULT hr;

    if(FAILED(hr = WINMM_GetChannelCount(mmdevice, &count)))
        return hr;
    if(!count)
        return E_UNEXPECTED;
    if(mmdevice->dataflow == eRender &&
            FAILED(hr = ISimpleAudioVolume_GetMasterVolume(mmdevice->session_volume, &master)))
        return hr;

    for(i = 0; i < 2; ++i){
        if(i < count){
            if(mmdevice->dataflow == eRender)
                hr = IChannelAudioVolume_GetChannelVolume(mmdevice->session_channels, i, &scalar);
            else
                hr = IAudioEndpointVolume_GetChannelVolumeLevelScalar(mmdevice->endpoint_volume, i, &scalar);
            if(FAILED(hr))
                return hr;
        }
        levels[i] = WINMM_LevelFromScalar((double)master * scalar);
    }
    return S_OK;
}

/* The session takes the louder level, and its channels the ratio to it */
static HRESULT WINMM_SetLevels(WINMM_MMDevice *mmdevice, const DWORD levels[2])
{
    DWORD master = max(levels[0], levels[1]);
    UINT32 count, i;
    HRESULT hr;

    if(FAILED(hr = WINMM_GetChannelCount(mmdevice, &count)))
        return hr;

    if(mmdevice->dataflow == eRender &&
            FAILED(hr = ISimpleAudioVolume_SetMasterVolume(mmdevice->session_volume, master / 65535.0f, NULL)))
        return hr;

    for(i = 0; i < count; ++i){
        DWORD level = i < 2 ? levels[i] : master;

        if(mmdevice->dataflow == eRender)
            hr = IChannelAudioVolume_SetChannelVolume(mmdevice->session_channels, i,
                    master ? (float)level / master : 1.0f, NULL);
        else
            hr = IAudioEndpointVolume_SetChannelVolumeLevelScalar(mmdevice->endpoint_volume, i,
                    level / 65535.0f, NULL);
        if(FAILED(hr))
            return hr;
    }
    return S_OK;
}

static HRESULT WINMM_GetMute(WINMM_MMDevice *mmdevice, BOOL *mute)
{
    if(mmdevice->dataflow == eRender)
        return ISimpleAudioVolume_GetMute(mmdevice->session_volume, mute);
    return IAudioEndpointVolume_GetMute(mmdevice->endpoint_volume, mute);
}

static HRESULT WINMM_SetMute(WINMM_MMDevice *mmdevice, BOOL mute)
{
    if(mmdevice->dataflow == eRender)
        return ISimpleAudioVolume_SetMute(mmdevice->session_volume, mute, NULL);
    return IAudioEndpointVolume_SetMute(mmdevice->endpoint_volume, mute, NULL);
}

static LRESULT WOD_Volume(WINMM_VolumeInfo *info, BOOL set)
{
    WINMM_MMDevice *mmdevice = info->mmdevice;
    MMRESULT mr;
    HRESULT hr;

    EnterCriticalSection(&mmdevice->lock);
    mr = WINMM_SetupMMDeviceVolume(mmdevice);
    if(mr == MMSYSERR_NOERROR){
        hr = set ? WINMM_SetLevels(mmdevice, info->levels) : WINMM_GetLevels(mmdevice, info->levels);
        if(FAILED(hr)){
            WARN("Volume access failed: %08lx\\n", hr);
            mr = MMSYSERR_ERROR;
        }
    }
    LeaveCriticalSection(&mmdevice->lock);

    return mr;
}

/* Every line has a mute control, then a volume control. The controls are
 * numbered from 1, those of the destination first. */
#define DST_LINE_ID 0xFFFF0000

static inline UINT WINMM_GetSourceLineCount(const WINMM_MMDevice *mmdevice)
{
    return mmdevice->dataflow == eRender ? 2 : 1;
}

static inline UINT WINMM_GetControlCount(const WINMM_MMDevice *mmdevice)
{
    return 2 * (1 + WINMM_GetSourceLineCount(mmdevice));
}

static inline BOOL WINMM_IsMuteControl(DWORD control)
{
    return control & 1;
}

static MMRESULT WINMM_AccessControl(WINMM_MMDevice *mmdevice, MIXERCONTROLDETAILS *control, BOOL set)
{
    BOOL is_mute = WINMM_IsMuteControl(control->dwControlID);
    DWORD *values = control->paDetails, levels[2];
    BOOL mute;
    HRESULT hr;

    C_ASSERT(sizeof(MIXERCONTROLDETAILS_UNSIGNED) == sizeof(DWORD));
    C_ASSERT(sizeof(MIXERCONTROLDETAILS_BOOLEAN) == sizeof(DWORD));

    if(!control->dwControlID || control->dwControlID > WINMM_GetControlCount(mmdevice))
        return MIXERR_INVALCONTROL;
    if(!values || control->cbDetails < sizeof(DWORD) || !control->cChannels ||
            control->cChannels > (is_mute ? 1 : 2))
        return MMSYSERR_INVALPARAM;

    if(is_mute){
        if(set)
            hr = WINMM_SetMute(mmdevice, values[0] != 0);
        else if(SUCCEEDED(hr = WINMM_GetMute(mmdevice, &mute)))
            values[0] = mute;
    }else if(set){
        levels[0] = min(values[0], 65535);
        levels[1] = control->cChannels > 1 ? min(values[1], 65535) : levels[0];
        hr = WINMM_SetLevels(mmdevice, levels);
    }else if(SUCCEEDED(hr = WINMM_GetLevels(mmdevice, levels))){
        values[0] = control->cChannels > 1 ? levels[0] : max(levels[0], levels[1]);
        if(control->cChannels > 1)
            values[1] = levels[1];
    }

    if(FAILED(hr)){
        WARN("Control access failed: %08lx\\n", hr);
        return MMSYSERR_ERROR;
    }
    return MMSYSERR_NOERROR;
}

static LRESULT MXD_ControlDetails(WINMM_ControlDetails *details, BOOL set)
{
    WINMM_MMDevice *mmdevice;
    MMRESULT mr;

    TRACE("(%p, %d)\\n", details->hmix, set);

    mmdevice = WINMM_GetMixerMMDevice(details->hmix, details->flags, NULL);
    if(!mmdevice)
        return MMSYSERR_INVALHANDLE;

    EnterCriticalSection(&mmdevice->lock);
    mr = WINMM_SetupMMDeviceVolume(mmdevice);
    if(mr == MMSYSERR_NOERROR)
        mr = WINMM_AccessControl(mmdevice, details->details, set);
    LeaveCriticalSection(&mmdevice->lock);

    return mr;
}

''')
r('MXD_GetControlDetails((WINMM_ControlDetails*)wparam)','MXD_ControlDetails((WINMM_ControlDetails*)wparam, FALSE)')
r('MXD_SetControlDetails((WINMM_ControlDetails*)wparam)','MXD_ControlDetails((WINMM_ControlDetails*)wparam, TRUE)')
i=s.index('UINT WINAPI waveOutGetVolume('); j=s.index('/****',i)
s=s[:i]+'''UINT WINAPI waveOutGetVolume(HWAVEOUT hWaveOut, DWORD *out)
{
    WINMM_VolumeInfo info;
    MMRESULT mr;

    TRACE("(%p, %p)\\n", hWaveOut, out);

    if(!out)
        return MMSYSERR_INVALPARAM;

    mr = WINMM_SendVolumeMessage(hWaveOut, WODM_GETVOLUME, &info);
    if(mr == MMSYSERR_NOERROR)
        *out = MAKELONG(info.levels[0], info.levels[1]);
    return mr;
}

'''+s[j:]
i=s.index('UINT WINAPI waveOutSetVolume('); j=s.index('/****',i)
s=s[:i]+'''UINT WINAPI waveOutSetVolume(HWAVEOUT hWaveOut, DWORD in)
{
    WINMM_VolumeInfo info;

    TRACE("(%p, %08lx)\\n", hWaveOut, in);

    info.levels[0] = LOWORD(in);
    info.levels[1] = HIWORD(in);
    return WINMM_SendVolumeMessage(hWaveOut, WODM_SETVOLUME, &info);
}

'''+s[j:]
k='''/**************************************************************************
 * 				waveOutGetVolume	[WINMM.@]
'''
r(k,'''/* Takes a device number, the mapper or an open handle */
static MMRESULT WINMM_SendVolumeMessage(HWAVEOUT wave, UINT msg, WINMM_VolumeInfo *info)
{
    UINT id = HandleToULong(wave);
    WINMM_Device *device;

    if(!WINMM_StartDevicesThread())
        return MMSYSERR_NODRIVER;

    if(WINMM_IsMapper(id))
        id = 0;
    if(id < g_outmmdevices_count){
        info->mmdevice = read_map(g_out_map, id);
    }else{
        device = WINMM_GetDeviceFromHWAVE((HWAVE)wave);
        if(!WINMM_ValidateAndLock(device))
            return MMSYSERR_BADDEVICEID;
        info->mmdevice = device->render ? device->parent : NULL;
        LeaveCriticalSection(&device->lock);
        if(!info->mmdevice)
            return MMSYSERR_BADDEVICEID;
    }

    return SendMessageW(g_devices_hwnd, msg, (WPARAM)info, 0);
}

'''+k)
# mixer lines
region('static UINT WINMM_GetVolumeLineControl(','/**************************************************************************\n * 				mixerGetLineControlsW','''/* the position of a line among all lines, the destination first */
static BOOL WINMM_GetLineIndex(WINMM_MMDevice *mmdevice, DWORD line, UINT *index)
{
    if(line == DST_LINE_ID)
        *index = 0;
    else if(!LOWORD(line) && HIWORD(line) < WINMM_GetSourceLineCount(mmdevice))
        *index = HIWORD(line) + 1;
    else
        return FALSE;
    return TRUE;
}

static void WINMM_GetLineControl(DWORD control, MIXERCONTROLW *ctl)
{
    BOOL is_mute = WINMM_IsMuteControl(control);
    UINT name = is_mute ? IDS_MUTE : IDS_VOLUME;

    ctl->dwControlID = control;
    ctl->dwControlType = is_mute ? MIXERCONTROL_CONTROLTYPE_MUTE : MIXERCONTROL_CONTROLTYPE_VOLUME;
    ctl->fdwControl = MIXERCONTROL_CONTROLF_UNIFORM;
    ctl->cMultipleItems = 0;
    LoadStringW(hWinMM32Instance, name, ctl->szShortName, MIXER_SHORT_NAME_CHARS);
    LoadStringW(hWinMM32Instance, name, ctl->szName, MIXER_LONG_NAME_CHARS);
    ctl->Bounds.dwMinimum = 0;
    ctl->Bounds.dwMaximum = is_mute ? 1 : 0xFFFF;
    ctl->Metrics.cSteps = is_mute ? 0 : 192;
}

''')
i=s.index('    switch(fdwControls & MIXER_GETLINECONTROLSF_QUERYMASK){'); j=s.index('/****',i)
s=s[:i]+'''    if(!lpmlcW->cControls || lpmlcW->cbmxctrl < sizeof(MIXERCONTROLW))
        return MMSYSERR_INVALPARAM;

    switch(fdwControls & MIXER_GETLINECONTROLSF_QUERYMASK){
    case MIXER_GETLINECONTROLSF_ALL:
        if(!WINMM_GetLineIndex(mmdevice, lpmlcW->dwLineID, &index))
            return MIXERR_INVALLINE;
        for(i = 0; i < min(lpmlcW->cControls, 2); ++i)
            WINMM_GetLineControl(2 * index + 1 + i, &lpmlcW->pamxctrl[i]);
        return MMSYSERR_NOERROR;
    case MIXER_GETLINECONTROLSF_ONEBYID:
        if(!lpmlcW->dwControlID || lpmlcW->dwControlID > WINMM_GetControlCount(mmdevice))
            return MIXERR_INVALCONTROL;
        index = (lpmlcW->dwControlID - 1) / 2;
        lpmlcW->dwLineID = index ? MAKELONG(0, index - 1) : DST_LINE_ID;
        WINMM_GetLineControl(lpmlcW->dwControlID, lpmlcW->pamxctrl);
        return MMSYSERR_NOERROR;
    case MIXER_GETLINECONTROLSF_ONEBYTYPE:
        if(!WINMM_GetLineIndex(mmdevice, lpmlcW->dwLineID, &index))
            return MIXERR_INVALLINE;
        if(lpmlcW->dwControlType == MIXERCONTROL_CONTROLTYPE_MUTE)
            WINMM_GetLineControl(2 * index + 1, lpmlcW->pamxctrl);
        else if(lpmlcW->dwControlType == MIXERCONTROL_CONTROLTYPE_VOLUME)
            WINMM_GetLineControl(2 * index + 2, lpmlcW->pamxctrl);
        else
            return MIXERR_INVALCONTROL;
        return MMSYSERR_NOERROR;
    }

    return MMSYSERR_NOTSUPPORTED;
}

@@LINES@@'''+s[j:]
i=s.index('UINT WINAPI mixerGetLineControlsW('); a='    WINMM_MMDevice *mmdevice;\n'; j=s.index(a,i); s=s[:j]+a+'    UINT index, i;\n'+s[j+len(a):]
i=s.index('@@LINES@@')
# keep text after marker beginning at the mixerGetLineInfoW banner
rest=s[i+9:]
s=s[:i]+'''static void WINMM_FillLineInfo(WINMM_MMDevice *mmdevice, UINT mmdev_index, UINT index,
        MIXERLINEW *info)
{
    BOOL is_out = mmdevice->dataflow == eRender, has_target;

    info->dwDestination = 0;
    /* volume & mute always affect all channels, so claim 1 channel */
    info->cChannels = 1;
    info->cControls = 2;

    LoadStringW(hWinMM32Instance, IDS_VOLUME, info->szShortName, MIXER_SHORT_NAME_CHARS);
    LoadStringW(hWinMM32Instance, IDS_MASTER_VOLUME, info->szName, MIXER_LONG_NAME_CHARS);

    if(!index){
        info->dwSource = ~0u;
        info->dwLineID = DST_LINE_ID;
        info->fdwLine = MIXERLINE_LINEF_ACTIVE;
        info->cConnections = WINMM_GetSourceLineCount(mmdevice);
        info->dwComponentType = is_out ? MIXERLINE_COMPONENTTYPE_DST_SPEAKERS :
                MIXERLINE_COMPONENTTYPE_DST_WAVEIN;
        info->Target.dwType = is_out ? MIXERLINE_TARGETTYPE_UNDEFINED : MIXERLINE_TARGETTYPE_WAVEIN;
        has_target = !is_out;
    }else{
        info->dwSource = index - 1;
        info->dwLineID = MAKELONG(0, index - 1);
        info->fdwLine = MIXERLINE_LINEF_ACTIVE | MIXERLINE_LINEF_SOURCE;
        info->cConnections = 0;
        info->Target.dwType = MIXERLINE_TARGETTYPE_UNDEFINED;
        has_target = is_out;
        if(!is_out){
            info->dwComponentType = mmdevice->src_component;
        }else if(index == 1){
            info->dwComponentType = MIXERLINE_COMPONENTTYPE_SRC_COMPACTDISC;
            LoadStringW(hWinMM32Instance, IDS_CDAUDIO_SHORT, info->szShortName, MIXER_SHORT_NAME_CHARS);
            LoadStringW(hWinMM32Instance, IDS_CDAUDIO, info->szName, MIXER_LONG_NAME_CHARS);
        }else{
            info->dwComponentType = MIXERLINE_COMPONENTTYPE_SRC_WAVEOUT;
            info->Target.dwType = MIXERLINE_TARGETTYPE_WAVEOUT;
        }
    }

    info->Target.dwDeviceID = mmdev_index;
    info->Target.wMid = has_target ? MM_MICROSOFT : 0xFFFF;
    info->Target.wPid = 0xFFFF;
    info->Target.vDriverVersion = 0;
    if(!has_target)
        info->Target.szPname[0] = '\\0';
    else
        lstrcpynW(info->Target.szPname, is_out ? mmdevice->out_caps.szPname : mmdevice->in_caps.szPname,
                ARRAY_SIZE(info->Target.szPname));
}

/* finds the first line with the wanted component type or target */
static UINT WINMM_FindLineInfo(WINMM_MMDevice *mmdevice, UINT mmdev_index, MIXERLINEW *info,
        BOOL by_target)
{
    MIXERLINEW line;
    UINT i;

    for(i = 0; i <= WINMM_GetSourceLineCount(mmdevice); ++i){
        line = *info;
        WINMM_FillLineInfo(mmdevice, mmdev_index, i, &line);
        if(by_target ? line.Target.dwType == info->Target.dwType &&
                line.Target.wMid == info->Target.wMid && line.Target.wPid == info->Target.wPid &&
                line.Target.vDriverVersion == info->Target.vDriverVersion &&
                !wcsncmp(line.Target.szPname, info->Target.szPname, ARRAY_SIZE(line.Target.szPname)) :
                line.dwComponentType == info->dwComponentType){
            *info = line;
            return MMSYSERR_NOERROR;
        }
    }

    TRACE("No line has component type %lx or target type %lu\\n", info->dwComponentType,
            info->Target.dwType);
    return MIXERR_INVALLINE;
}

'''+rest
region('    case MIXER_GETLINEINFOF_DESTINATION:\n        return WINMM_GetDest','    TRACE("Returning INVALFLAG on these','''    case MIXER_GETLINEINFOF_DESTINATION:
        if(lpmliW->dwDestination)
            return MIXERR_INVALLINE;
        index = 0;
        break;
    case MIXER_GETLINEINFOF_SOURCE:
        if(lpmliW->dwDestination || lpmliW->dwSource >= WINMM_GetSourceLineCount(mmdevice))
            return MIXERR_INVALLINE;
        index = lpmliW->dwSource + 1;
        break;
    case MIXER_GETLINEINFOF_LINEID:
        if(!WINMM_GetLineIndex(mmdevice, lpmliW->dwLineID, &index))
            return MIXERR_INVALLINE;
        break;
    case MIXER_GETLINEINFOF_COMPONENTTYPE:
        return WINMM_FindLineInfo(mmdevice, mmdev_index, lpmliW, FALSE);
    case MIXER_GETLINEINFOF_TARGETTYPE:
        return WINMM_FindLineInfo(mmdevice, mmdev_index, lpmliW, TRUE);
    default:
        TRACE("Returning INVALFLAG on these flags: %lx\\n", fdwInfo);
        return MMSYSERR_INVALFLAG;
    }

    WINMM_FillLineInfo(mmdevice, mmdev_index, index, lpmliW);
    return MMSYSERR_NOERROR;
}

@@CUT@@''')
i=s.index('@@CUT@@'); j=s.index('/****',i); s=s[:i]+s[j:]
r('    UINT mmdev_index;\n    WINMM_MMDevice *mmdevice;\n\n    TRACE("(%p, %p, %lx)\\n", hmix, lpmliW','    UINT mmdev_index, index;\n    WINMM_MMDevice *mmdevice;\n\n    TRACE("(%p, %p, %lx)\\n", hmix, lpmliW')
open(f,'w').write(s)
m=open('mci.c').read()
m=m.replace('CurrentVersion\\\\MCI";','CurrentVersion\\\\MCI32";').replace('L"MCI", libName','L"MCI32", libName').replace('DRIVER_GetLibName(dev, L"MCI"','DRIVER_GetLibName(dev, L"MCI32"')
open('mci.c','w').write(m)
h=open('resource.h').read(); h=h.replace('#define IDS_MUTE           1003\n','#define IDS_MUTE           1003\n#define IDS_CDAUDIO_SHORT  1004\n#define IDS_CDAUDIO        1005\n'); open('resource.h','w').write(h)
