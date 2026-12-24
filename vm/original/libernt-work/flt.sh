#!/bin/bash
# flt.sh start end : filtered log by time
awk -v a=$1 -v b=$2 'match($0,/^\[ *[0-9]+\.[0-9]+\]/){t=substr($0,2,RLENGTH-2)+0} t>=a&&t<=b' full.log | grep -avE "usbxhci|usbport|usbhub|USBH_|QueryAdapterInfo|CSendToMenu|CloseAdapter|EnumAdapters|ndr_marshall|CHILD_CONNECTION|QueryBusRel|PnpDispatch|ChildPdo|NUM_AVAIL|AVAIL_MODES|OpenAdapterFrom|target\[|EnsureShared|CommitVidPnTo|TDR   #|TDR engine|PagingQueue|nvspcap" | cut -c1-240
