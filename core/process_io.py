"""Bytes read from disk by a process and its children (Windows only).

Used as a real progress signal for the TopStats combiner: it reads every fight
file once while it works, so bytes read over total input bytes tracks how far
it has got. TopStats.exe is a one-file bundle whose work runs in a child
process, so the whole process tree is counted. Returns None where unsupported.
"""
import sys


def tree_read_bytes(root_pid: int):
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_ulonglong) for n in (
                "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                        ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t),
                        ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                        ("th32ParentProcessID", wintypes.DWORD),
                        ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                        ("szExeFile", ctypes.c_wchar * 260)]

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k32.OpenProcess.restype = wintypes.HANDLE
        snap = k32.CreateToolhelp32Snapshot(0x2, 0)  # TH32CS_SNAPPROCESS
        if not snap or snap == wintypes.HANDLE(-1).value:
            return None
        parents = {}
        try:
            entry = PROCESSENTRY32W(); entry.dwSize = ctypes.sizeof(entry)
            ok = k32.Process32FirstW(snap, ctypes.byref(entry))
            while ok:
                parents[entry.th32ProcessID] = entry.th32ParentProcessID
                ok = k32.Process32NextW(snap, ctypes.byref(entry))
        finally:
            k32.CloseHandle(snap)
        tree, grew = {int(root_pid)}, True
        while grew:
            grew = False
            for pid, parent in parents.items():
                if parent in tree and pid not in tree and pid != parent:
                    tree.add(pid); grew = True
        total = 0
        for pid in tree:
            handle = k32.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
            if not handle:
                continue
            try:
                counters = IO_COUNTERS()
                if k32.GetProcessIoCounters(handle, ctypes.byref(counters)):
                    total += counters.ReadTransferCount
            finally:
                k32.CloseHandle(handle)
        return total
    except Exception:
        return None
