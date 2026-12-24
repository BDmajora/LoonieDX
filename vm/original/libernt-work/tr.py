d='dll/win32/audioses/'
P="ULONG __cdecl DbgPrintEx(ULONG, ULONG, const char *, ...);\n#define TMP(...) DbgPrintEx(101, 0, __VA_ARGS__)\n"
s=open(d+'sessionnotify.c').read()
s=s.replace("static INIT_ONCE notify_once",P+"static INIT_ONCE notify_once",1)
s=s.replace("        if ((event = OpenEventW(EVENT_MODIFY_STATE, FALSE, name)))","        event = OpenEventW(EVENT_MODIFY_STATE, FALSE, name); TMP(\"TMP %lu send to %S: %p %lu\\n\", GetCurrentProcessId(), name, event, GetLastError());\n        if (event)")
s=s.replace("        while (take_record(&sequence, &record))\n        {\n","        while (take_record(&sequence, &record))\n        {\n            TMP(\"TMP %lu got call %d origin %lu kind %d\\n\", GetCurrentProcessId(), record.call, record.session.origin, record.session.event.kind);\n")
s=s.replace("    *slot = process;\n","    *slot = process; TMP(\"TMP %lu listens\\n\", process);\n")
open(d+'sessionnotify.c','w').write(s)
s=open(d+'sessions.c').read()
s=s.replace("static void announce_event(",P+"static void announce_event(",1).replace("    if (snapshot.fresh)\n","    TMP(\"TMP %lu session fresh %d\\n\", GetCurrentProcessId(), snapshot.fresh);\n    if (snapshot.fresh)\n")
open(d+'sessions.c','w').write(s)
