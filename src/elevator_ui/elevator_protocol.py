import ctypes


class ElevatorInputs(ctypes.Structure):
    _fields_ = [
        ("stop_simulation", ctypes.c_bool),
        ("hall_up_raw", ctypes.c_uint8),
        ("hall_down_raw", ctypes.c_uint8),
        ("cabin_raw", ctypes.c_uint8),
    ]


class ElevatorOutputs(ctypes.Structure):
    _fields_ = [
        ("hall_up_requests", ctypes.c_uint8),
        ("hall_down_requests", ctypes.c_uint8),
        ("cabin_requests", ctypes.c_uint8),
    ]
