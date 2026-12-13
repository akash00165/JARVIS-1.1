"""Local speech-to-text insertion. No clipboard, Enter key or submit action."""
import ctypes as c
from ctypes import wintypes as w
import time,re

def phrase(text):
    return re.sub(r'^(?:jarvis |hey buddy |ultron )','', ' '.join(re.findall('[a-z]+',text.lower())))
def starts(text):
    return phrase(text) in ('start dictation','start typing','dictation mode','type what i say','start dictating')

class GUI(c.Structure):
    _fields_=[('size',w.DWORD),('flags',w.DWORD)]+[(s,w.HWND) for s in ('active','focus','capture','menu','move','caret')]+[('rect',w.RECT)]
class Key(c.Structure):
    _fields_=[('vk',w.WORD),('scan',w.WORD),('flags',w.DWORD),('time',w.DWORD),('extra',c.c_size_t)]
class Mouse(c.Structure):
    _fields_=[('x',w.LONG),('y',w.LONG),('data',w.DWORD),('flags',w.DWORD),('time',w.DWORD),('extra',c.c_size_t)]
class Payload(c.Union):
    _fields_=[('key',Key),('mouse',Mouse)]
class Input(c.Structure):
    _fields_=[('type',w.DWORD),('payload',Payload)]
def target():
    import win32gui as g, win32process
    hwnd=g.GetForegroundWindow()
    if not hwnd:return
    cls=g.GetClassName(hwnd)
    if cls not in ('Notepad','Chrome_WidgetWin_1'): return
    tid,pid=win32process.GetWindowThreadProcessId(hwnd)
    api=c.windll.kernel32
    api.OpenProcess.restype=w.HANDLE
    proc=api.OpenProcess(0x1000,0,pid)
    if not proc:return
    try:
        path=c.create_unicode_buffer(2048)
        n=w.DWORD(len(path))
        if not api.QueryFullProcessImageNameW(w.HANDLE(proc),0,path,c.byref(n)):return
        exe=path.value.split('\\')[-1].lower()
    finally:
        api.CloseHandle(w.HANDLE(proc))
    if exe not in ('notepad.exe','chrome.exe','msedge.exe'):return
    gui=GUI()
    gui.size=c.sizeof(gui)
    if not c.windll.user32.GetGUIThreadInfo(tid,c.byref(gui)) or not gui.focus or gui.menu:return
    if exe=='notepad.exe' and 'edit' not in g.GetClassName(gui.focus).lower():return
    return hwnd,pid,gui.focus,exe,'' if exe=='notepad.exe' else g.GetWindowText(hwnd)

def insert(text,dest):
    u=c.windll.user32
    if any(u.GetAsyncKeyState(k)&0x8000 for k in (16,17,18,91,92)):return False
    data=''.join(ch if ch.isprintable() else ' ' for ch in text).encode('utf-16-le')
    for start in range(0,len(data),64):
        if target()!=dest:return False
        inputs=[]
        for off in range(start,min(len(data),start+64),2):
            unit=int.from_bytes(data[off:off+2],'little')
            for flag in (4,6):
                inputs.append(Input(1,Payload(key=Key(0,unit,flag,0,0))))
        batch=(Input*len(inputs))(*inputs)
        if u.SendInput(len(inputs),batch,c.sizeof(Input))!=len(inputs):return False
    return True

class Writer:
    def __init__(self):
        self.dest=None
        self.until=0
        self.count=0
    def start(self):
        self.dest=target()
        self.until=time.monotonic()+90
        self.count=0
        return 'Dictation on. Speak now.' if self.dest else 'Click inside Notepad or a Chrome or Edge text field, then say start dictation.'
    def end(self):
        self.dest=None
    def check(self):
        if self.dest and (time.monotonic()>=self.until or target()!=self.dest):
            self.end()
            return 'Dictation stopped because the window changed or time ran out.'
    def write(self,text):
        if not self.dest:return 'Dictation is off.'
        if phrase(text) in ('stop','stop typing','stop dictation','end dictation','finish dictation','stop dictating','go to sleep'):
            self.end()
            return 'Dictation off.'
        if self.check() or not insert((' ' if self.count else '')+text.strip(),self.dest):
            self.end()
            return 'Dictation stopped. Check the cursor and text.'
        self.count+=1
        self.until=time.monotonic()+90
