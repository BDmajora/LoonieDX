# Settings shared by every VM tool. Override any of them in the environment.
VM=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export LDX_TREE=${LDX_TREE:-$HOME/libernt}                        # operating system tree, path without spaces
export LDX_WORK=${LDX_WORK:-$HOME/.local/share/lonniedx}          # VM state, results and screenshots
export LDX_WIN11=${LDX_WIN11:-$HOME/win11-ref}                    # Windows 11 reference image
export LDX_OUT64=${LDX_OUT64:-$LDX_TREE/output-Clang-amd64-debug}
export LDX_OUT32=${LDX_OUT32:-$LDX_TREE/output-Clang-i386-debug}
export LDX_ISO=${LDX_ISO:-$LDX_OUT64/LiberNT.iso}
export LDX_READY=${LDX_READY:-compositor initialized}             # serial log line that means the desktop is up
export LDX_SYMBOLIZER=${LDX_SYMBOLIZER:-$(command -v llvm-symbolizer || ls /usr/lib/llvm-*/bin/llvm-symbolizer 2>/dev/null | tail -1)}
mkdir -p "$LDX_WORK"
