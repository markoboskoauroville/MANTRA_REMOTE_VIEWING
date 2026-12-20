#!/usr/bin/env python3
"""phonevnc: work a phone from the Mac through Mantra Remote Viewing's own VNC share (SHARE THIS PHONE, port 5900),
over Tailscale, with NO adb (Marko, 20.12.2026: one phone on mobile data, no Wi-Fi: "We go with way 1").

  phonevnc shot [out.png]              the phone's screen as a PNG (default: /tmp/claude-501/phonevnc.png)
  phonevnc size                        the screen's width and height in pixels
  phonevnc tap X Y                     a tap (picture pixels, as in the shot)
  phonevnc long X Y [MS]               a long press (default 800 ms)
  phonevnc swipe X1 Y1 X2 Y2 [MS]      a swipe (default 300 ms; 80..1500)
  phonevnc scroll up|down X Y          the wheel: up = the page comes down
  phonevnc type "TEXT"                 typed into the focused field
  phonevnc key back|home|recents|enter|backspace
  phonevnc send FILE...                the file to the phone's Downloads by Taildrop (tailscale file cp), no adb
  phonevnc record OUT.mp4 [SECONDS]    a screen recording through the share (default 30 s, 10 frames/s, ffmpeg)
  phonevnc tapdelay X Y [N]            tap N times (default 3) and time each tap until the first changed pixels arrive
  phonevnc check                       the share answers? (no password needed)

Options (before the command): --host 100.67.149.40 (nothing-phone-2a) --port 5900 --pass-file FILE
The password is read from --pass-file, $PHONEVNC_PASS_FILE or ~/Downloads/API/nothing-vnc.txt (first line) and is never
printed. Empty file = the share runs with no password. Taps and typing need Claude Control (accessibility) on in the app;
without it the share is VIEW ONLY and input is silently dropped by the phone.
Server side: android/app/src/main/java/com/mantra/remote/VncServer.kt (ZRLE solid/palette/raw tiles, Raw).
"""
import os, socket, struct, subprocess, sys, time, zlib

HOST, PORT = '100.67.149.40', 5900
TAILDROP_TARGET = 'nothing-phone-2a'
PASS_FILE = os.path.expanduser('~/Downloads/API/nothing-vnc.txt')
KEYS = {'back': 0xff1b, 'esc': 0xff1b, 'home': 0xff50, 'recents': 0xff67, 'enter': 0xff0d, 'return': 0xff0d,
        'backspace': 0xff08, 'delete': 0xff08}


def die(msg, code=1):
    print('phonevnc: ' + msg, file=sys.stderr); sys.exit(code)


def password(path):
    path = path or os.environ.get('PHONEVNC_PASS_FILE') or PASS_FILE
    if not os.path.exists(path):
        die(f'no password file {path}: write the password from the app card SHARE THIS PHONE into it (one line)')
    with open(path) as f:
        return f.readline().rstrip('\r\n')


def des_response(pw, challenge):
    from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
    from cryptography.hazmat.primitives.ciphers import Cipher, modes
    key = bytes(int(f'{b:08b}'[::-1], 2) for b in (pw.encode('latin-1', 'replace')[:8] + b'\0' * 8)[:8])
    e = Cipher(TripleDES(key * 3), modes.ECB()).encryptor()
    return e.update(challenge) + e.finalize()


class Vnc:
    def __init__(self, host, port, pw, timeout=20):
        try:
            self.s = socket.create_connection((host, port), timeout=timeout)
        except OSError as e:
            die(f'{host}:{port} does not answer ({e}). On the phone: Mantra Remote Viewing → SHARE THIS PHONE (VNC) on, START.', 2)
        self.s.settimeout(timeout)
        ver = self.read(12)
        if not ver.startswith(b'RFB '): die('not a VNC server')
        self.s.sendall(b'RFB 003.008\n')
        n = self.read(1)[0]
        if n == 0: die('server refused: ' + self.read(struct.unpack('>I', self.read(4))[0]).decode(errors='replace'))
        types = self.read(n)
        if 2 in types and pw:
            self.s.sendall(b'\x02'); self.s.sendall(des_response(pw, self.read(16)))
        elif 1 in types:
            self.s.sendall(b'\x01')
        elif 2 in types:
            self.s.sendall(b'\x02'); self.s.sendall(des_response('', self.read(16)))
        else: die(f'no security type I know: {list(types)}')
        if struct.unpack('>I', self.read(4))[0] != 0:
            reason = b''
            try: reason = self.read(struct.unpack('>I', self.read(4))[0])
            except Exception: pass
            die('LOGIN REFUSED: ' + (reason.decode(errors='replace') or 'wrong password') +
                ' (5 wrong passwords block this address for 60 s)', 3)
        self.s.sendall(b'\x01')                                     # shared
        self.w, self.h = struct.unpack('>HH', self.read(4))
        self.read(16)
        self.read(struct.unpack('>I', self.read(4))[0])             # name
        # 32 bpp, depth 24, little endian, true colour, R<<16 G<<8 B: CPIXEL = 3 bytes B,G,R
        self.s.sendall(struct.pack('>B3xBBBBHHHBBB3x', 0, 32, 24, 0, 1, 255, 255, 255, 16, 8, 0))
        self.s.sendall(struct.pack('>BxH', 2, 2) + struct.pack('>ii', 16, 0))   # ZRLE, Raw
        self.z = zlib.decompressobj()
        self.mask = 0

    def read(self, n):
        b = bytearray()
        while len(b) < n:
            c = self.s.recv(n - len(b))
            if not c: raise ConnectionError('the phone closed the link')
            b += c
        return bytes(b)

    def shot(self, incremental=False, send=True):
        # incremental (record): only changed tiles come, drawn over the last picture
        if send: self.s.sendall(struct.pack('>BBHHHH', 3, 1 if incremental else 0, 0, 0, self.w, self.h))
        if not incremental or getattr(self, 'img', None) is None or len(self.img) != self.w * self.h * 3:
            self.img = bytearray(self.w * self.h * 3)
        img = self.img
        while True:
            t = self.read(1)[0]
            if t == 0: break
            if t == 2: continue                                      # bell
            if t == 3: self.read(7); self.read(struct.unpack('>I', self.read(4))[0]); continue
            die(f'unexpected message {t}')
        self.read(1); nrect = struct.unpack('>H', self.read(2))[0]
        for _ in range(nrect):
            x, y, w, h, enc = struct.unpack('>HHHHi', self.read(12))
            if enc == 0:
                raw = self.read(w * h * 4)
                for r in range(h):
                    for c in range(w):
                        o = (r * w + c) * 4; d = ((y + r) * self.w + x + c) * 3
                        img[d:d + 3] = bytes((raw[o + 2], raw[o + 1], raw[o]))
            elif enc == 16:
                data = self.z.decompress(self.read(struct.unpack('>I', self.read(4))[0]))
                self._zrle(img, data, x, y, w, h)
            elif enc == -223:
                self.w, self.h = w, h; self.img = None; return self.shot()
            else: die(f'encoding {enc} not known')
        return self.w, self.h, bytes(img)

    def _zrle(self, img, d, x, y, w, h):
        p = 0; W = self.w
        for ty in range(y, y + h, 64):
            th = min(64, y + h - ty)
            for tx in range(x, x + w, 64):
                tw = min(64, x + w - tx)
                sub = d[p]; p += 1
                if sub == 1:
                    px = bytes((d[p + 2], d[p + 1], d[p])); p += 3
                    row = px * tw
                    for r in range(th):
                        o = ((ty + r) * W + tx) * 3; img[o:o + tw * 3] = row
                elif 2 <= sub <= 16:
                    pal = [bytes((d[p + 3 * i + 2], d[p + 3 * i + 1], d[p + 3 * i])) for i in range(sub)]; p += 3 * sub
                    bits = 1 if sub <= 2 else 2 if sub <= 4 else 4
                    per = 8 // bits; rowbytes = (tw + per - 1) // per; m = (1 << bits) - 1
                    for r in range(th):
                        o = ((ty + r) * W + tx) * 3
                        line = bytearray()
                        for i in range(tw):
                            b = d[p + i // per]; sh = 8 - bits * (i % per + 1)
                            line += pal[(b >> sh) & m]
                        img[o:o + tw * 3] = line; p += rowbytes
                elif sub == 0:
                    for r in range(th):
                        o = ((ty + r) * W + tx) * 3
                        seg = d[p:p + tw * 3]; p += tw * 3
                        line = bytearray(tw * 3); line[0::3] = seg[2::3]; line[1::3] = seg[1::3]; line[2::3] = seg[0::3]
                        img[o:o + tw * 3] = line
                else: die(f'ZRLE subencoding {sub} not known')

    def pointer(self, mask, x, y):
        self.s.sendall(struct.pack('>BBHH', 5, mask, max(0, min(self.w - 1, x)), max(0, min(self.h - 1, y))))

    def key(self, sym):
        self.s.sendall(struct.pack('>BBxxI', 4, 1, sym) + struct.pack('>BBxxI', 4, 0, sym))

    def press(self, x1, y1, x2, y2, ms):
        self.pointer(1, x1, y1)
        steps = max(1, ms // 40)
        for i in range(1, steps + 1):
            time.sleep(ms / 1000 / steps)
            self.pointer(1, round(x1 + (x2 - x1) * i / steps), round(y1 + (y2 - y1) * i / steps))
        self.pointer(0, x2, y2)

    def close(self):
        time.sleep(0.3); self.s.close()


def png(path, w, h, rgb):
    try:
        from PIL import Image
        Image.frombytes('RGB', (w, h), rgb).save(path)
    except ImportError:
        raw = b''.join(b'\0' + rgb[r * w * 3:(r + 1) * w * 3] for r in range(h))
        def chunk(t, b): return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
                    chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def main(a):
    host, port, pf = HOST, PORT, None
    while a and a[0].startswith('--'):
        o = a.pop(0)
        if o == '--host': host = a.pop(0)
        elif o == '--port': port = int(a.pop(0))
        elif o == '--pass-file': pf = a.pop(0)
        else: die('unknown option ' + o)
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return
    cmd, args = a[0], a[1:]
    if cmd == 'send':
        if not args: die('send FILE...')
        r = subprocess.run(['tailscale', 'file', 'cp', *args, TAILDROP_TARGET + ':'])
        if r.returncode == 0: print(f'sent {len(args)} file(s) to {TAILDROP_TARGET} by Taildrop (phone: Downloads)')
        sys.exit(r.returncode)
    if cmd == 'check':
        try:
            with socket.create_connection((host, port), timeout=8) as s:
                print('SHARE ON:', s.recv(12).decode().strip(), f'at {host}:{port}')
        except OSError as e: die(f'SHARE OFF ({e})', 2)
        return
    v = Vnc(host, port, password(pf))
    try:
        if cmd == 'size': print(v.w, v.h)
        elif cmd == 'shot':
            out = args[0] if args else '/tmp/claude-501/phonevnc.png'
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            t = time.time(); w, h, rgb = v.shot(); png(out, w, h, rgb)
            print(f'{out} {w}x{h} in {time.time() - t:.1f} s')
        elif cmd == 'record':
            # wall-clock video: each tenth of a second gets the newest picture, so pauses keep their real length. The phone
            # answers an incremental request only when something changed, so a reader thread waits for it meanwhile.
            import threading
            out = args[0] if args else '/tmp/claude-501/phonevnc.mp4'; secs = float(args[1]) if len(args) > 1 else 30
            w, h, rgb = v.shot(); fps = 10; last = [rgb, 0]
            def reader():
                v.s.settimeout(None)
                while True:
                    try: nw, nh, nrgb = v.shot(incremental=True)
                    except Exception: return
                    if (nw, nh) == (w, h): last[0] = nrgb; last[1] += 1
            threading.Thread(target=reader, daemon=True).start()
            ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                   '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                                   '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', out], stdin=subprocess.PIPE)
            t0 = time.time()
            for n in range(int(secs * fps)):
                ff.stdin.write(bytes(last[0]))
                time.sleep(max(0, t0 + (n + 1) / fps - time.time()))
            ff.stdin.close(); ff.wait()
            print(f'{out} {w}x{h}, {secs:.0f} s, {last[1]} updates from the phone')
        elif cmd == 'tapdelay':
            # an incremental request is waiting at the phone before the tap, so the first update that comes is the change
            # the tap made: tap sent -> first changed tiles received (ms)
            x, y = map(int, args[:2]); n = int(args[2]) if len(args) > 2 else 3
            v.shot(); out = []
            for i in range(n):
                # below the status bar only: its clock and recording timer change on their own every second
                top = 160; v.s.sendall(struct.pack('>BBHHHH', 3, 1, 0, top, v.w, v.h - top)); time.sleep(0.3)
                t = time.time(); v.pointer(1, x, y); time.sleep(0.03); v.pointer(0, x, y)
                v.shot(incremental=True, send=False)             # returns when the phone sent its update
                out.append((time.time() - t) * 1000); time.sleep(1.2)
            print('tap -> picture ms:', ', '.join(f'{m:.0f}' for m in out), f'(median {sorted(out)[len(out)//2]:.0f})')
        elif cmd == 'tap': x, y = map(int, args[:2]); v.pointer(1, x, y); time.sleep(0.05); v.pointer(0, x, y); print('tap', x, y)
        elif cmd == 'long':
            x, y = map(int, args[:2]); ms = int(args[2]) if len(args) > 2 else 800
            v.pointer(1, x, y); time.sleep(ms / 1000); v.pointer(0, x, y); print('long', x, y, ms)
        elif cmd == 'swipe':
            x1, y1, x2, y2 = map(int, args[:4]); ms = int(args[4]) if len(args) > 4 else 300
            v.press(x1, y1, x2, y2, max(80, min(1500, ms))); print('swipe', x1, y1, x2, y2, ms)
        elif cmd == 'scroll':
            d = args[0]; x, y = map(int, args[1:3]) if len(args) >= 3 else (v.w // 2, v.h // 2)
            b = 8 if d == 'up' else 16
            v.pointer(b, x, y); v.pointer(0, x, y); print('scroll', d)
        elif cmd == 'type':
            # all letters in one burst (the app types what arrives within 80 ms in one go); long text in pieces of 40
            text = ' '.join(args)
            for i in range(0, len(text), 40):
                burst = b''
                for ch in text[i:i + 40]:
                    c = ord(ch)
                    sym = 0xff0d if ch == '\n' else c if 0x20 <= c <= 0x7e or 0xa0 <= c <= 0xff else 0x01000000 | c
                    burst += struct.pack('>BBxxI', 4, 1, sym) + struct.pack('>BBxxI', 4, 0, sym)
                v.s.sendall(burst); time.sleep(0.4)
            print('typed', len(text), 'characters')
        elif cmd == 'key':
            if not args or args[0] not in KEYS: die('key ' + '|'.join(KEYS))
            v.key(KEYS[args[0]]); print('key', args[0])
        else: die('unknown command ' + cmd)
    finally:
        v.close()


if __name__ == '__main__':
    main(sys.argv[1:])
