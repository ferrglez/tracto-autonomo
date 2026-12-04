#!/usr/bin/env python3
import socket
import curses
import time
VM_IP="10.43.0.10"
ARDUINO=("10.43.0.20",5005)
def main(screen):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind((VM_IP,0))
        def send(p,a):
            sock.sendto(f"{p},{a}".encode(),ARDUINO)
        screen.nodelay(True)
        p,a=0,90
        last=0
        try:
            send(0,90)
            while True:
                k=screen.getch()
                if k in (ord('w'),ord('W')): p=min(255,p+10)
                elif k in (ord('s'),ord('S')): p=max(0,p-10)
                elif k in (ord('a'),ord('A')): a=max(0,a-15)
                elif k in (ord('d'),ord('D')): a=min(180,a+15)
                elif k in (ord('c'),ord('C')): a=90
                elif k==32: p,a=0,90;send(p,a)
                elif k in (ord('q'),ord('Q')): break
                now=time.monotonic()
                if now-last>=0.05: send(p,a);last=now
                screen.erase()
                h,w=screen.getmaxyx()
                for i,line in enumerate(["CASCAD-IA | TELEOP","W/S motor | A/D direccion | C centro","SPACE STOP | Q salir",f"PWM: {p} | Servo: {a}",f"UDP: {ARDUINO}"]):
                    if i<h-1 and w>1: screen.addnstr(i,0,line,w-1)
                screen.refresh()
                time.sleep(0.01)
        finally:
            for _ in range(5):
                try: send(0,90)
                except OSError: pass
                time.sleep(0.05)
if __name__=="__main__":
    curses.wrapper(main)
