import ctypes
from ctypes import wintypes

# --- Windows Biometric Framework Constants ---
WINBIO_TYPE_FINGERPRINT = 0x00000008
WINBIO_POOL_SYSTEM = 0x00000001
WINBIO_FLAG_DEFAULT = 0x00000000
WINBIO_ID_TYPE_SID = 3

# Load the Windows Biometric DLL
try:
    winbio = ctypes.windll.winbio
except AttributeError:
    winbio = None

# Define Structure for Biometric Unit
class WINBIO_UNIT_SCHEMA(ctypes.Structure):
    _fields_ = [
        ("UnitId", ctypes.c_uint32),
        ("PoolType", ctypes.c_uint32),
        ("BiometricFactor", ctypes.c_uint32),
        ("SensorSubType", ctypes.c_uint32),
        ("Capabilities", ctypes.c_uint32),
        ("DeviceInstanceId", ctypes.c_wchar * 260),
        ("Description", ctypes.c_wchar * 260),
        ("Manufacturer", ctypes.c_wchar * 260),
        ("Model", ctypes.c_wchar * 260),
        ("SerialNumber", ctypes.c_wchar * 260),
        ("FirmwareVersion", ctypes.c_wchar * 20),
    ]

def scan_fingerprint():
    """
    Connects to the System Pool and waits for a fingerprint scan.
    Returns: (Boolean success, String status_message)
    """
    if not winbio:
        return False, "Biometric Service Not Found"

    session_handle = ctypes.c_uint32(0)
    unit_id = ctypes.c_uint32(0)
    reject_detail = ctypes.c_uint32(0)
    identity = ctypes.c_void_p()
    sub_factor = ctypes.c_ubyte(0)

    # 1. Open Session
    res = winbio.WinBioOpenSession(
        WINBIO_TYPE_FINGERPRINT,
        WINBIO_POOL_SYSTEM,
        WINBIO_FLAG_DEFAULT,
        None,
        0,
        None,
        ctypes.byref(session_handle)
    )

    if res != 0:
        return False, f"Sensor Access Error: {hex(res)}"

    # 2. Locate the Sensor
    res = winbio.WinBioLocateSensor(session_handle, ctypes.byref(unit_id))
    if res != 0:
        winbio.WinBioCloseSession(session_handle)
        return False, "Sensor Not Found / Busy"

    # 3. Identify the User (This waits for the touch)
    res = winbio.WinBioIdentify(
        session_handle,
        ctypes.byref(unit_id),
        ctypes.byref(identity),
        ctypes.byref(sub_factor),
        ctypes.byref(reject_detail)
    )

    winbio.WinBioCloseSession(session_handle)

    if res == 0:
        return True, "Identity Verified"
    else:
        # Common reject codes could be mapped here if needed
        return False, "Fingerprint Not Recognized"