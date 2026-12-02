#!/usr/bin/env python3
"""Relay an Agent Client Protocol (ACP) stream between stdio and a socket.

AionUi talks to its builtin agents over stdio (``opencode acp``, ``hermes acp``).
ACP has no network transport, so an agent that runs in another Home Assistant
add-on cannot be spawned directly. This script bridges the two sides:

    connect  "<url>"                  (inside the AionUi add-on)
    listen   "<url>" -- <command...>  (inside the add-on that owns the agent)

Both modes use the same ``tcp://host:port`` / ``unix:///path/to.sock`` syntax.
Only the Python standard library is used.
"""

import argparse
import socket
import subprocess
import sys
import threading
import urllib.parse

BUFFER = 65536


def open_endpoint(url, listen=False):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme == "tcp":
        if not parsed.hostname:
            raise SystemExit(f"missing host in endpoint: {url}")
        address = (parsed.hostname, parsed.port or 7800)
        sock = socket.socket(socket.AF_INET6 if ":" in parsed.hostname else socket.AF_INET,
                             socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if listen:
            sock.bind(address)
            sock.listen(8)
        else:
            sock.connect(address)
        return sock
    if parsed.scheme == "unix":
        if not parsed.path:
            raise SystemExit(f"missing path in endpoint: {url}")
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        if listen:
            try:
                sock.bind(parsed.path)
                sock.listen(8)
            except OSError as err:
                raise SystemExit(f"cannot listen on {parsed.path}: {err}")
        else:
            sock.connect(parsed.path)
        return sock
    raise SystemExit(f"unsupported endpoint (use tcp:// or unix://): {url}")


def socket_to_stream(sock, stream):
    """Copy socket bytes into a stream until the peer closes its side."""
    try:
        while True:
            chunk = sock.recv(BUFFER)
            if not chunk:
                break
            stream.write(chunk)
            stream.flush()
    except OSError:
        pass
    finally:
        try:
            stream.close()
        except OSError:
            pass


def stream_to_socket(stream, sock):
    """Copy stream bytes into a socket, half-closing the socket on EOF.

    Only the write direction is shut down: the peer still has to send its
    response back over the same connection.
    """
    try:
        while True:
            chunk = stream.read(BUFFER)
            if not chunk:
                break
            sock.sendall(chunk)
    except OSError:
        pass
    finally:
        try:
            sock.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def close_quietly(sock):
    try:
        sock.close()
    except OSError:
        pass


def run_connect(url):
    sock = open_endpoint(url)
    reader = threading.Thread(target=socket_to_stream, args=(sock, sys.stdout.buffer))
    reader.daemon = True
    reader.start()
    stream_to_socket(sys.stdin.buffer, sock)
    reader.join()
    close_quietly(sock)


def run_listen(url, command):
    listener = open_endpoint(url, listen=True)
    while True:
        conn, _ = listener.accept()
        threading.Thread(target=serve_connection, args=(conn, command), daemon=True).start()


def serve_connection(conn, command):
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    threads = [
        threading.Thread(target=socket_to_stream, args=(conn, process.stdin)),
        threading.Thread(target=stream_to_socket, args=(process.stdout, conn)),
    ]
    for thread in threads:
        thread.daemon = True
        thread.start()
    for thread in threads:
        thread.join()
    process.wait()
    close_quietly(conn)


def main(argv):
    parser = argparse.ArgumentParser(description="ACP stdio <-> socket bridge")
    parser.add_argument("mode", choices=("connect", "listen"))
    parser.add_argument("url", help="tcp://host:port or unix:///path")
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="command to spawn per connection (listen mode)")
    args = parser.parse_args(argv)

    if args.mode == "connect":
        run_connect(args.url)
        return 0
    command = [part for part in args.command if part != "--"]
    if not command:
        parser.error("listen mode needs a command after --")
    run_listen(args.url, command)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
