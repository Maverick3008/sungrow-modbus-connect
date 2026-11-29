"""Read-only Modbus TCP transport."""
import socket
import struct

def read_exact(sock, n):
    data = b''
    while len(data) < n:
        chunk = sock.recv(n-len(data))
        if not chunk:
            raise OSError("Connection closed")
        data += chunk
    return data

def read_registers(sock, slave, address, count):
    sock.sendall(struct.pack('>HHHBBHH', 1, 0, 6, slave, 4, address, count))
    tid, proto, length, unit = struct.unpack('>HHHB', read_exact(sock, 7))
    if tid != 1 or proto != 0 or unit != slave or not 2 <= length <= 254:
        raise OSError('Invalid Modbus header')
    body = read_exact(sock, length-1)
    if body[0] != 4 or len(body) != 2+count*2 or body[1] != count*2:
        raise OSError(f'Modbus response error at {address}: {body.hex()}')
    return body[2:]

def decode(raw, reg):
    kind = reg['type']
    if kind.endswith('sw'):
        raw = raw[2:4] + raw[:2]
    if kind == 'int8be':
        raw = raw[:1]
    value = int.from_bytes(raw, 'big', signed=kind.startswith('int'))
    return round(value * reg['scale'] + reg['offset'], 3)

def poll(config, regs):
    result = {}
    with socket.create_connection((config['host'], config['port']), timeout=5) as sock:
        sock.settimeout(5)
        # Group contiguous registers only; never read undocumented gaps.
        blocks = []
        for reg in sorted(regs, key=lambda r: r['address']):
            if blocks and reg['address'] <= blocks[-1][1] and reg['address']+reg['count']-blocks[-1][0] <= 100:
                blocks[-1][1] = max(blocks[-1][1], reg['address']+reg['count'])
                blocks[-1][2].append(reg)
            else:
                blocks.append([reg['address'], reg['address']+reg['count'], [reg]])
        for start, end, members in blocks:
            raw = read_registers(sock, config['slave'], start, end-start)
            for reg in members:
                pos = (reg['address']-start)*2
                result[reg['address']] = decode(raw[pos:pos+reg['count']*2], reg)
    return result
