import ctypes


class ElevatorInputs(ctypes.Structure):
    _fields_ = [
        ("simulation_stop", ctypes.c_bool),
        ("hall_up_raw", ctypes.c_uint8),
        ("hall_down_raw", ctypes.c_uint8),
        ("cabin_raw", ctypes.c_uint8),
    ]


class ElevatorOutputs(ctypes.Structure):
    _fields_ = [
        ("simulation_step_counter", ctypes.c_uint64),
        ("hall_up_requests", ctypes.c_uint8),
        ("hall_down_requests", ctypes.c_uint8),
        ("cabin_requests", ctypes.c_uint8),
    ]
