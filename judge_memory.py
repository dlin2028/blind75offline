"""Read judge worker memory use in bytes using the host's process accounting."""

import os
import sys
from pathlib import Path


if sys.platform == "darwin":
    import ctypes
    import resource

    class ProcessUsage(ctypes.Structure):
        # rusage_info_v0 from <sys/resource.h>.
        _fields_ = [
            ("uuid", ctypes.c_ubyte * 16),
            ("user_time", ctypes.c_uint64),
            ("system_time", ctypes.c_uint64),
            ("package_idle_wakeups", ctypes.c_uint64),
            ("interrupt_wakeups", ctypes.c_uint64),
            ("pageins", ctypes.c_uint64),
            ("wired_size", ctypes.c_uint64),
            ("resident_size", ctypes.c_uint64),
            ("physical_footprint", ctypes.c_uint64),
            ("start_time", ctypes.c_uint64),
            ("exit_time", ctypes.c_uint64),
        ]

    proc_pid_rusage = ctypes.CDLL("/usr/lib/libproc.dylib").proc_pid_rusage
    proc_pid_rusage.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ProcessUsage)]
    proc_pid_rusage.restype = ctypes.c_int

    def process_memory(pid):
        usage = ProcessUsage()
        if proc_pid_rusage(pid, 0, ctypes.byref(usage)) == 0:
            return max(usage.resident_size, usage.physical_footprint)
        return 0

    def peak_memory():
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

elif sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [
            ("size", wintypes.DWORD),
            ("page_faults", wintypes.DWORD),
            ("peak_working_set", ctypes.c_size_t),
            ("working_set", ctypes.c_size_t),
            ("peak_paged_pool", ctypes.c_size_t),
            ("paged_pool", ctypes.c_size_t),
            ("peak_nonpaged_pool", ctypes.c_size_t),
            ("nonpaged_pool", ctypes.c_size_t),
            ("pagefile", ctypes.c_size_t),
            ("peak_pagefile", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32")
    open_process = kernel32.OpenProcess
    open_process.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    open_process.restype = wintypes.HANDLE
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [wintypes.HANDLE]
    close_handle.restype = wintypes.BOOL
    get_process_memory = kernel32.K32GetProcessMemoryInfo
    get_process_memory.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD,
    ]
    get_process_memory.restype = wintypes.BOOL

    def process_memory(pid):
        process_query_limited_information = 0x1000
        handle = open_process(process_query_limited_information, False, pid)
        if not handle:
            return 0
        try:
            counters = ProcessMemoryCounters()
            counters.size = ctypes.sizeof(counters)
            if get_process_memory(handle, ctypes.byref(counters), counters.size):
                return max(counters.peak_working_set, counters.peak_pagefile)
            return 0
        finally:
            close_handle(handle)

    def peak_memory():
        return process_memory(os.getpid())

else:
    import resource

    def process_memory(pid):
        try:
            with Path(f"/proc/{pid}/status").open() as status:
                for line in status:
                    if line.startswith("VmHWM:"):
                        return int(line.split()[1]) * 1024
        except OSError:
            pass
        return 0

    def peak_memory():
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
