import sys,socket
s=socket.create_connection(('127.0.0.1',int(sys.argv[1]))); s.settimeout(560); s.send(' '.join(sys.argv[2:]).encode()); print(s.recv(999).decode())
