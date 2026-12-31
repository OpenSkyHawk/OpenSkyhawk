#!/usr/bin/env python3
"""Grab a DS1000Z screen over raw SCPI (port 5555). Throwaway bench helper —
the LXI/VXI-11 path times out on firmware 00.04.02.SP4."""
import socket, sys

def grab(host, path, port=5555):
    s = socket.create_connection((host, port), timeout=10)
    s.settimeout(45)
    # Firmware 00.04.02 wants the bare query (returns BMP); newer ones take
    # ON,OFF,PNG. Try bare first and hunt for the IEEE 488.2 block header.
    s.sendall(b':DISP:DATA?\n')
    hdr = b''
    while b'#' not in hdr:
        chunk = s.recv(1)
        if not chunk:
            raise RuntimeError(f'no block header, got {hdr!r}')
        hdr += chunk
        if len(hdr) > 64:
            raise RuntimeError(f'no block header in {hdr!r}')
    hdr = b'#'
    while len(hdr) < 2:
        hdr += s.recv(2 - len(hdr))
    ndigits = int(hdr[1:2])
    length = b''
    while len(length) < ndigits:
        length += s.recv(ndigits - len(length))
    n = int(length)
    buf = b''
    while len(buf) < n:
        chunk = s.recv(min(65536, n - len(buf)))
        if not chunk: break
        buf += chunk
    s.close()
    open(path, 'wb').write(buf)
    return len(buf)

if __name__ == '__main__':
    host = sys.argv[1] if len(sys.argv) > 1 else '<lab-host>'
    path = sys.argv[2] if len(sys.argv) > 2 else 'scope.png'
    print(f'{grab(host, path)} bytes -> {path}')
