import json,os,re
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from urllib.error import HTTPError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def location():
    return Path(os.environ['LOCALAPPDATA'])/'JarvisVoice'/'router.bin'

def load():
    import win32crypt
    return json.loads(win32crypt.CryptUnprotectData(location().read_bytes(),None,None,None,1)[1])

def save(config):
    import win32crypt
    path=location()
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(win32crypt.CryptProtectData(json.dumps(config).encode(),'Jarvis',None,None,None,1))

def chat(messages,config=None):
    base,model,key=config if config else load()
    base=base.strip().rstrip('/')
    if not re.fullmatch(r'http://(?:localhost|127\.0\.0\.1):[0-9]{1,5}/v1',base) or not 0<int(base.split(':')[-1].split('/')[0])<=65535:
        raise ValueError()
    if not key or not key.isascii() or not key.isprintable() or ' ' in key or not model:
        raise ValueError()
    body=json.dumps(dict(model=model,messages=messages,stream=False)).encode()
    req=Request(base+'/chat/completions',body,{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=75) as r:
        answer=json.load(r)['choices'][0]['message']['content']
    if not isinstance(answer,str) or not answer.strip():
        raise ValueError()
    return answer.strip()

def setup():
    import tkinter as tk
    from tkinter import messagebox
    import threading,queue
    root=tk.Tk()
    root.title('Jarvis | FreeLLMAPI')
    root.configure(padx=24,pady=20)
    defaults=['http://localhost:3001/v1','auto','']
    if location().exists():
        try: defaults=load()
        except Exception: pass
    entries=[]
    for i,title in enumerate(['Local base URL','Model or routing strategy','Unified API key']):
        tk.Label(root,text=title).pack(anchor='w')
        e=tk.Entry(root,width=56,show='*' if i==2 else '')
        e.insert(0,defaults[i])
        e.pack(pady=5)
        entries.append(e)
    tk.Label(root,text='Test sends “Reply with OK” via your enabled providers.\\nChat sends questions and recent conversation to those providers.'.replace('\\n','\n')).pack(pady=10)
    q=queue.Queue()
    def test(cfg):
        try:
            chat([dict(role='user',content='Reply with OK')],cfg)
            save(cfg)
            q.put('')
        except HTTPError as e:
            q.put('HTTP '+str(e.code)+' • Check unified key, providers, quota and model.')
        except ValueError:
            q.put('Check the local /v1 URL, key, model and chat response format.')
        except Exception:
            q.put('Could not connect or save settings. Check FreeLLMAPI and try again.')
    def poll():
        if q.empty():
            root.after(150,poll)
            return
        err=q.get()
        if err:
            button.configure(state='normal',text='Test and save')
            for e in entries: e.configure(state='normal')
            messagebox.showerror('Setup',err)
        else:
            messagebox.showinfo('Jarvis','Chat test passed. Settings saved for this Windows user.')
            root.destroy()
    def start():
        cfg=[e.get().strip() for e in entries]
        for e in entries: e.configure(state='disabled')
        button.configure(state='disabled',text='Testing...')
        threading.Thread(target=test,args=(cfg,),daemon=True).start()
        poll()
    button=tk.Button(root,text='Test and save',command=start)
    button.pack()
    root.mainloop()
if __name__=='__main__':
    setup()
