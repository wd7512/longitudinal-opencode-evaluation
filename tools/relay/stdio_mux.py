"""Carry many TCP connections over one stdin/stdout pipe (e.g. ssh login 'srun --overlap ...').

node mode (runs inside the Slurm job):  listen on 127.0.0.1:PORT; each accepted connection is
    framed onto stdout and replies are read from stdin.
laptop mode: start CMD (the ssh+srun command running node mode) and, for each connection the
    node opens, connect to HOST:PORT locally (the ssh -L tunnel to the model server).

Frame: type (1 byte: O open, D data, C close) | conn id (4 bytes) | length (4 bytes) | payload.
Standard library only; Python 3.8+.
"""
import asyncio
import struct
import sys
import time

HDR = struct.Struct("!cII")


class Mux:
    def __init__(self, reader, writer, log):
        self.r, self.w, self.log = reader, writer, log
        self.conns = {}  # id -> StreamWriter
        self.wlock = asyncio.Lock()

    async def send(self, kind, cid, data=b""):
        async with self.wlock:
            self.w.write(HDR.pack(kind, cid, len(data)) + data)
            await self.w.drain()

    async def pump(self, cid, reader):
        """Local socket -> pipe."""
        try:
            while True:
                data = await reader.read(65536)
                if not data:
                    break
                await self.send(b"D", cid, data)
        except (ConnectionError, OSError):
            pass
        finally:
            if self.conns.pop(cid, None) is not None:
                await self.send(b"C", cid)

    def close(self, cid):
        w = self.conns.pop(cid, None)
        if w is not None:
            w.close()

    async def read_frames(self, on_open):
        """Pipe -> local sockets."""
        while True:
            hdr = await self.r.readexactly(HDR.size)
            kind, cid, n = HDR.unpack(hdr)
            data = await self.r.readexactly(n) if n else b""
            if kind == b"O":
                await on_open(cid)
            elif kind == b"D":
                w = self.conns.get(cid)
                if w is not None:
                    w.write(data)
                    try:
                        await w.drain()
                    except (ConnectionError, OSError):
                        self.close(cid)
                        await self.send(b"C", cid)
            elif kind == b"C":
                self.close(cid)


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, file=sys.stderr, flush=True)


async def node(port):
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader(limit=1 << 22)
    await loop.connect_read_pipe(lambda: asyncio.StreamReaderProtocol(reader), sys.stdin.buffer)
    wt, wp = await loop.connect_write_pipe(asyncio.streams.FlowControlMixin, sys.stdout.buffer)
    writer = asyncio.StreamWriter(wt, wp, None, loop)
    mux = Mux(reader, writer, log)
    next_id = [0]

    async def accept(r, w):
        next_id[0] += 1
        cid = next_id[0]
        mux.conns[cid] = w
        await mux.send(b"O", cid)
        await mux.pump(cid, r)

    async def no_open(cid):  # the laptop never opens connections
        await mux.send(b"C", cid)

    for attempt in range(12):  # a relay that just died may still hold the port for a moment
        try:
            server = await asyncio.start_server(accept, "127.0.0.1", port)
            break
        except OSError as e:
            log(f"node: cannot listen on 127.0.0.1:{port} ({e}); retry {attempt + 1}")
            await asyncio.sleep(5)
    else:
        sys.exit(f"node: port {port} stayed busy")
    log(f"node: listening on 127.0.0.1:{port}")
    async with server:
        await mux.read_frames(no_open)


async def laptop(host, port, cmd):
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=1 << 22)
    mux = Mux(proc.stdout, proc.stdin, log)

    async def on_open(cid):
        try:
            r, w = await asyncio.open_connection(host, port)
        except OSError as e:
            log(f"conn {cid}: cannot reach {host}:{port}: {e}")
            await mux.send(b"C", cid)
            return
        mux.conns[cid] = w
        asyncio.ensure_future(mux.pump(cid, r))

    log(f"laptop: relaying node connections to {host}:{port}")
    try:
        await mux.read_frames(on_open)
    except asyncio.IncompleteReadError:
        log("laptop: pipe closed")
    return await proc.wait()


if __name__ == "__main__":
    if sys.argv[1] == "node":
        asyncio.run(node(int(sys.argv[2])))
    elif sys.argv[1] == "laptop":
        sys.exit(asyncio.run(laptop(sys.argv[2], int(sys.argv[3]), sys.argv[4:])))
    else:
        sys.exit("usage: stdio_mux.py node PORT | laptop HOST PORT CMD...")
