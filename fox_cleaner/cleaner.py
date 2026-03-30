import os
import shutil
import ctypes
import ctypes.wintypes
import psutil
import tempfile


def get_size_mb(size_bytes: int) -> float:
    return round(size_bytes / (1024 * 1024), 2)


def clean_temp_folder(path: str) -> int:
    """Delete files/folders in a temp directory. Returns bytes freed."""
    freed = 0
    if not os.path.exists(path):
        return 0
    for entry in os.scandir(path):
        try:
            if entry.is_file(follow_symlinks=False):
                size = entry.stat().st_size
                os.remove(entry.path)
                freed += size
            elif entry.is_dir(follow_symlinks=False):
                size = sum(
                    f.stat().st_size
                    for f in os.scandir(entry.path)
                    if f.is_file()
                )
                shutil.rmtree(entry.path, ignore_errors=True)
                freed += size
        except (PermissionError, OSError):
            pass
    return freed


def clean_browser_cache() -> int:
    """Clean Chrome and Edge cache folders. Returns bytes freed."""
    local = os.environ.get("LOCALAPPDATA", "")
    cache_paths = [
        os.path.join(local, r"Google\Chrome\User Data\Default\Cache\Cache_Data"),
        os.path.join(local, r"Google\Chrome\User Data\Default\Code Cache"),
        os.path.join(local, r"Microsoft\Edge\User Data\Default\Cache\Cache_Data"),
        os.path.join(local, r"Microsoft\Edge\User Data\Default\Code Cache"),
    ]
    freed = 0
    for path in cache_paths:
        try:
            freed += clean_temp_folder(path)
        except (PermissionError, OSError):
            pass
    return freed


def _enable_privilege(privilege_name: str) -> bool:
    """Enable a Windows privilege for the current process."""
    SE_PRIVILEGE_ENABLED = 0x00000002
    TOKEN_ADJUST_PRIVILEGES = 0x0020
    TOKEN_QUERY = 0x0008

    class LUID(ctypes.Structure):
        _fields_ = [("LowPart", ctypes.c_ulong), ("HighPart", ctypes.c_long)]

    class LUID_AND_ATTRIBUTES(ctypes.Structure):
        _fields_ = [("Luid", LUID), ("Attributes", ctypes.c_ulong)]

    class TOKEN_PRIVILEGES(ctypes.Structure):
        _fields_ = [("PrivilegeCount", ctypes.c_ulong),
                    ("Privileges", LUID_AND_ATTRIBUTES * 1)]

    advapi32 = ctypes.windll.advapi32
    kernel32 = ctypes.windll.kernel32

    h_token = ctypes.wintypes.HANDLE()
    if not advapi32.OpenProcessToken(
        kernel32.GetCurrentProcess(),
        TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY,
        ctypes.byref(h_token)
    ):
        return False

    luid = LUID()
    if not advapi32.LookupPrivilegeValueW(None, privilege_name, ctypes.byref(luid)):
        kernel32.CloseHandle(h_token)
        return False

    tp = TOKEN_PRIVILEGES()
    tp.PrivilegeCount = 1
    tp.Privileges[0].Luid = luid
    tp.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED

    advapi32.AdjustTokenPrivileges(h_token, False, ctypes.byref(tp), 0, None, None)
    kernel32.CloseHandle(h_token)
    return True


def _get_system_cache_bytes() -> int:
    """Return standby/cache memory size via GetPerformanceInfo (psapi)."""
    class PERFORMANCE_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("cb",                ctypes.c_ulong),
            ("CommitTotal",       ctypes.c_size_t),
            ("CommitLimit",       ctypes.c_size_t),
            ("CommitPeak",        ctypes.c_size_t),
            ("PhysicalTotal",     ctypes.c_size_t),
            ("PhysicalAvailable", ctypes.c_size_t),
            ("SystemCache",       ctypes.c_size_t),
            ("KernelTotal",       ctypes.c_size_t),
            ("KernelPaged",       ctypes.c_size_t),
            ("KernelNonpaged",    ctypes.c_size_t),
            ("PageSize",          ctypes.c_size_t),
            ("HandleCount",       ctypes.c_ulong),
            ("ProcessCount",      ctypes.c_ulong),
            ("ThreadCount",       ctypes.c_ulong),
        ]
    pi = PERFORMANCE_INFORMATION()
    pi.cb = ctypes.sizeof(pi)
    ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(pi), pi.cb)
    return pi.SystemCache * pi.PageSize


def clear_standby_list() -> tuple[int, int]:
    """Flush Windows standby memory list.
    Returns (standby_before_bytes, standby_after_bytes)."""
    _enable_privilege("SeProfileSingleProcessPrivilege")
    standby_before = _get_system_cache_bytes()

    ntdll = ctypes.windll.ntdll
    command = ctypes.c_int(4)  # MemoryPurgeStandbyList
    ntdll.NtSetSystemInformation(80, ctypes.byref(command), ctypes.sizeof(command))

    standby_after = _get_system_cache_bytes()
    return standby_before, standby_after


def run_cleanup() -> dict:
    """Run full cleanup. Returns freed disk and memory in MB."""
    # --- Disk ---
    disk_freed = 0
    for path in [tempfile.gettempdir(), r"C:\Windows\Temp"]:
        try:
            disk_freed += clean_temp_folder(path)
        except (PermissionError, OSError):
            pass
    disk_freed += clean_browser_cache()

    # --- Memory ---
    standby_before, standby_after = clear_standby_list()

    return {
        "freed_disk_mb": get_size_mb(disk_freed),
        "standby_before_mb": get_size_mb(standby_before),
        "standby_after_mb": get_size_mb(standby_after),
        "freed_mem_mb": get_size_mb(max(0, standby_before - standby_after)),
    }
