"""A proxy that lets a trial reach only the named hosts, on port 443. Runs in a container of the base image.

    python3 proxy.py PORT HOST [HOST ...]

It answers only CONNECT requests (how a program asks a proxy for an HTTPS connection) to a named host on port 443,
and refuses everything else. It prints one line for each request, which the scripts keep as network.log.
"""
import asyncio
import sys
import time

PORT, HOSTS = int(sys.argv[1]), set(sys.argv[2:])


def log(text):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), text, flush=True)


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        writer.close()


async def handle(reader, writer):
    try:
        head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 30)
    except (asyncio.TimeoutError, asyncio.IncompleteReadError, asyncio.LimitOverrunError, ConnectionError):
        writer.close()
        return
    parts = head.split(b"\r\n", 1)[0].decode(errors="replace").split()
    host, _, port = (parts[1] if len(parts) == 3 else "").rpartition(":")
    if len(parts) != 3 or parts[0] != "CONNECT" or port != "443" or host not in HOSTS:
        log(f"refused {' '.join(parts[:2])[:200]}")
        writer.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
        await writer.drain()
        writer.close()
        return
    try:
        up_reader, up_writer = await asyncio.wait_for(asyncio.open_connection(host, 443), 30)
    except (OSError, asyncio.TimeoutError):
        log(f"unreachable {host}")
        writer.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
        writer.close()
        return
    log(f"allowed {host}")
    writer.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
    await writer.drain()
    await asyncio.gather(pipe(reader, up_writer), pipe(up_reader, writer))


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", PORT)
    log(f"listening on port {PORT}; allowed hosts: {' '.join(sorted(HOSTS))}")
    async with server:
        await server.serve_forever()


asyncio.run(main())
