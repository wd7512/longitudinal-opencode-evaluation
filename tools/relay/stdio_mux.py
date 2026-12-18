"""Carry many TCP connections over one stdin/stdout pipe (e.g. ssh login 'srun --overlap ...').

node mode (runs inside the Slurm job):  listen on 127.0.0.1:PORT; each accepted connection is
    framed onto stdout and replies are read from stdin.
laptop mode: start CMD (the ssh+srun command running node mode) and, for each connection the
    node opens, connect to HOST:PORT locally (the ssh -L tunnel to the model server).

Frame: type (1 byte: O open, D data, C close) | conn id (4 bytes) | length (4 bytes) | payload.
Standard library only; Python 3.8+.

Laptop mode with STDIO_MUX_METER=<file> also times every request as it passes through this
device (read-only; nothing is added to the traffic) and appends one JSON line per response:
when the request left, the first response byte, the first data chunk, the first and last token
events, and vLLM's usage counts. Times are seconds after the request's first byte left here.
"""
import asyncio
import json
import os
import struct
import sys
import time

HDR = struct.Struct("!cII")


class Meter:
    """Passive per-request timing of HTTP/SSE traffic between the node and the model server."""

    TOKEN_KEYS = ("content", "reasoning", "reasoning_content", "tool_calls")

    def __init__(self, path):
        self.path, self.st = path, {}

    def req(self, cid, data):
        s = self.st.get(cid)
        if s is None or s["t_resp"] is not None:  # a new request on this connection
            if s is not None:
                self.flush(cid)
            s = self.st[cid] = {"t_req": time.time(), "req_bytes": 0, "t_resp": None, "status": None,
                                "t_chunk": None, "t_tok": None, "t_last": None, "usage": None,
                                "events": 0, "buf": b"", "done": False}
        s["req_bytes"] += len(data)

    def resp(self, cid, data):
        s = self.st.get(cid)
        if s is None:
            return
        t = time.time()
        if s["t_resp"] is None:
            s["t_resp"] = t
            first = data.split(b"\r\n", 1)[0].decode("latin-1", "replace")
            s["status"] = first[:40]
        s["buf"] += data
        *lines, s["buf"] = s["buf"].split(b"\n")
        for line in lines:
            line = line.strip()
            if not line.startswith(b"data: "):
                continue
            payload = line[6:]
            if payload == b"[DONE]":
                s["done"] = True
                self.flush(cid)
                return
            try:
                ev = json.loads(payload)
            except ValueError:
                continue
            s["events"] += 1
            if s["t_chunk"] is None:
                s["t_chunk"] = t
            for c in ev.get("choices") or []:
                d = c.get("delta") or {}
                if any(d.get(k) for k in self.TOKEN_KEYS):
                    if s["t_tok"] is None:
                        s["t_tok"] = t
                    s["t_last"] = t
            if ev.get("usage"):
                s["usage"] = ev["usage"]

    def flush(self, cid):
        s = self.st.pop(cid, None)
        if s is None or s["t_resp"] is None:
            return
        t0 = s["t_req"]
        rel = lambda x: None if x is None else round(x - t0, 4)  # noqa: E731
        u = s["usage"] or {}
        comp = u.get("completion_tokens")
        row = {"t_req": round(t0, 3), "req_bytes": s["req_bytes"], "status": s["status"],
               "stream": s["events"] > 0, "done": s["done"], "first_byte_s": rel(s["t_resp"]),
               "first_chunk_s": rel(s["t_chunk"]), "first_token_s": rel(s["t_tok"]),
               "last_token_s": rel(s["t_last"]), "prompt_tokens": u.get("prompt_tokens"),
               "completion_tokens": comp,
               "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens")}
        if comp and s["t_tok"] and s["t_last"] and s["t_last"] - s["t_tok"] > 0.5:
            row["tok_per_s_after_first_token"] = round(comp / (s["t_last"] - s["t_tok"]), 2)
        if comp and s["t_chunk"] and s["t_last"] and s["t_last"] - s["t_chunk"] > 0.5:
            row["tok_per_s_after_first_chunk"] = round(comp / (s["t_last"] - s["t_chunk"]), 2)
        with open(self.path, "a") as f:
            f.write(json.dumps(row) + "\n")


class Mux:
    def __init__(self, reader, writer, log, meter=None):
        self.r, self.w, self.log, self.meter = reader, writer, log, meter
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
                if self.meter:
                    self.meter.resp(cid, data)
                await self.send(b"D", cid, data)
        except (ConnectionError, OSError):
            pass
        finally:
            if self.meter:
                self.meter.flush(cid)
            if self.conns.pop(cid, None) is not None:
                await self.send(b"C", cid)

    def close(self, cid):
        if self.meter:
            self.meter.flush(cid)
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
                    if self.meter:
                        self.meter.req(cid, data)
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
    meter_path = os.environ.get("STDIO_MUX_METER")
    mux = Mux(proc.stdout, proc.stdin, log, Meter(meter_path) if meter_path else None)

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
