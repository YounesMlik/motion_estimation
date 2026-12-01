from multiprocessing import Array, Lock
from typing import Any, Self


class SharedChannel_old:
    def __init__(self, size: int) -> None:
        self.data: Any = Array("i", size, lock=False)
        self.lock = Lock()

    def write(self, *values: int) -> None:
        """Atomically replace the entire shared state."""
        if len(values) != len(self.data):
            raise ValueError(f"Expected {len(self.data)} values, got {len(values)}")

        with self.lock:
            self.data[:] = values

    def read(self) -> tuple[int, ...]:
        """Atomically retrieve a consistent snapshot."""
        with self.lock:
            return tuple(self.data)


import fcntl
import mmap
import os
import struct
import tempfile


class SharedChannel:
    def __init__(self, size: int) -> None:
        if size <= 0:
            raise ValueError("size must be positive")

        fd, path = tempfile.mkstemp(prefix="elevator-channel-")

        self._initialize(size, path, owner=True)

        try:
            os.ftruncate(fd, self._struct.size)
            self._open(fd)
            self.write(*([0] * size))
        except Exception:
            if self._map is not None:
                self._map.close()
            os.close(fd)
            os.unlink(path)
            raise

    @classmethod
    def attach(cls, path: str, size: int) -> "SharedChannel":
        if size <= 0:
            raise ValueError("size must be positive")

        channel = cls.__new__(cls)
        channel._initialize(size, path, owner=False)

        fd = os.open(path, os.O_RDWR)

        try:
            if os.fstat(fd).st_size != channel._struct.size:
                raise ValueError("SharedChannel size mismatch")

            channel._open(fd)
        except Exception:
            os.close(fd)
            raise

        return channel

    def _initialize(self, size: int, path: str, owner: bool) -> None:
        self.size = size
        self._struct = struct.Struct(f"<{size}i")
        self.path = path
        self.owner = owner
        self._fd = -1
        self._map = None

    def _open(self, fd: int) -> None:
        self._fd = fd
        self._map = mmap.mmap(
            fd,
            self._struct.size,
            access=mmap.ACCESS_WRITE,
        )

    def write(self, *values: int) -> None:
        if len(values) != self.size:
            raise ValueError(f"Expected {self.size} values, got {len(values)}")

        if self._map is None:
            raise RuntimeError("Channel is closed")

        fcntl.flock(self._fd, fcntl.LOCK_EX)
        try:
            self._struct.pack_into(self._map, 0, *values)
        finally:
            fcntl.flock(self._fd, fcntl.LOCK_UN)

    def read(self) -> tuple[int, ...]:
        if self._map is None:
            raise RuntimeError("Channel is closed")

        fcntl.flock(self._fd, fcntl.LOCK_SH)
        try:
            return self._struct.unpack_from(self._map)
        finally:
            fcntl.flock(self._fd, fcntl.LOCK_UN)

    def close(self) -> None:
        if self._map is not None:
            self._map.close()
            self._map = None

        if self._fd >= 0:
            os.close(self._fd)
            self._fd = -1

        if self.owner:
            os.unlink(self.path)
            self.owner = False

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_) -> None:
        self.close()
