#!/usr/bin/env python3
"""listen.py ADDR PORT...: LAB stand-in services. Accepts TCP connections and answers with one line."""
import socket, sys, threading
def serve(addr, port):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind((addr, port)); s.listen(16)
    while True:
        c, _ = s.accept(); c.sendall(f"lab service on {addr}:{port}\n".encode()); c.close()
for p in sys.argv[2:]: threading.Thread(target=serve, args=(sys.argv[1], int(p)), daemon=True).start()
threading.Event().wait()
