import ctypes
import mmap
import os
import tempfile
from typing import cast

if os.name == "nt":
    import msvcrt  # noqa: F401, RUF100
else:
    import fcntl  # noqa: F401, RUF100


class SharedChannel[T: ctypes.Structure]:
    @classmethod
    def create[U: ctypes.Structure](cls, data_type: type[U]) -> "SharedChannel[U]":
        """Must call close() to clean up."""
        channel = cast(SharedChannel[U], cls.__new__(cls))
        channel._initialize(data_type, owner=True)

        fd, channel.path = tempfile.mkstemp(
            prefix="elevator-channel-",
            dir="/dev/shm" if os.path.isdir("/dev/shm") else None,
        )

        try:
            os.ftruncate(fd, channel.size)
            channel._open(fd)
            channel.write(data_type())
        except Exception:
            if channel._map is not None:
                channel._map.close()
            os.close(fd)
            os.unlink(channel.path)
            raise

        return channel

    @classmethod
    def attach[U: ctypes.Structure](
        cls, path: str, data_type: type[U]
    ) -> "SharedChannel[U]":
        """Must call close() to clean up."""
        channel = cast(SharedChannel[U], cls.__new__(cls))
        channel._initialize(data_type, owner=False)
        channel.path = path

        fd = os.open(path, os.O_RDWR)

        try:
            if os.fstat(fd).st_size != channel.size:
                raise ValueError("SharedChannel size mismatch")

            channel._open(fd)
        except Exception:
            os.close(fd)
            raise

        return channel

    def _initialize(self, data_type: type[T], owner: bool) -> None:
        self.data_type = data_type
        self.size = ctypes.sizeof(data_type)
        self.owner = owner
        self.path = ""
        self._fd = -1
        self._map = None

    def _open(self, fd: int) -> None:
        self._fd = fd
        self._map = mmap.mmap(
            fd,
            self.size,
            access=mmap.ACCESS_WRITE,
        )

    def write(self, value: T) -> None:
        if not isinstance(value, self.data_type):
            raise TypeError(f"Expected {self.data_type.__name__}")

        if self._map is None:
            raise RuntimeError("Channel is closed")

        _lock_file(self._fd, exclusive=True)
        try:
            self._map.seek(0)
            self._map.write(bytes(value))
        finally:
            _unlock_file(self._fd)

    def read(self) -> T:
        if self._map is None:
            raise RuntimeError("Channel is closed")

        _lock_file(self._fd, exclusive=False)
        try:
            self._map.seek(0)
            return self.data_type.from_buffer_copy(self._map.read(self.size))
        finally:
            _unlock_file(self._fd)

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

    def __enter__(self) -> "SharedChannel[T]":
        return self

    def __exit__(self, *_) -> None:
        self.close()


def _lock_file(fd, exclusive: bool) -> None:
    if os.name == "nt":
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
    else:
        fcntl.flock(
            fd,
            fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH,
        )


def _unlock_file(fd) -> None:
    if os.name == "nt":
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(fd, fcntl.LOCK_UN)
