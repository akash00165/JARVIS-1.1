"""Resolve explicitly requested local items without reading their contents."""
from pathlib import Path
import os,re,time,unicodedata
from collections import deque

DIRS={'desktop':'Desktop','documents':'Personal','downloads':'{374DE290-123F-4565-9164-39C4925E467B}',
      'music':'My Music','pictures':'My Pictures','videos':'My Video'}
TYPES={'pdf':'pdf','word':'docx','excel':'xlsx','powerpoint':'pptx','text':'txt',
       'photo':'jpg jpeg png webp','image':'jpg jpeg png webp','video':'mp4 mov mkv',
       'audio':'mp3 wav m4a','presentation':'pptx','spreadsheet':'xlsx csv'}
EXT=set(' '.join(TYPES.values()).split())|{'md','gif','odt','ods','odp','flac'}
TYPES.update({x:x for x in EXT})
def norm(name):
    s=''.join(c for c in unicodedata.normalize('NFKD',name.casefold()) if not unicodedata.combining(c))
    s=re.sub(r'\bp[. ]+d[. ]+f\b','pdf',s)
    s=re.sub(r'\bpower point\b','powerpoint',s)
    return ' '.join(re.findall(r'[^\W_]+',s))

def roots():
    dirs={k:Path.home()/k.title() for k in DIRS}
    if os.name=='nt':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as h:
                for k,v in DIRS.items():
                    try: dirs[k]=Path(os.path.expandvars(winreg.QueryValueEx(h,v)[0]))
                    except OSError: pass
        except OSError: pass
    dirs['jarvis']=Path(__file__).resolve().parent
    return dirs

def open_item(path,folder):
    try:
        if path.is_symlink() or not (path.is_dir() if folder else path.is_file() and path.suffix.lower()[1:] in EXT):
            return 'That item is unavailable or unsupported.'
        os.startfile(str(path),'open')
        return 'Opening '+(path.name or str(path))+'.'
    except (OSError,ValueError):
        return 'Windows could not open that item. Check its location and default app.'

def find_items(bases,q,folder,extensions):
    todo=deque((d,0) for d in bases)
    hits=[]
    count=0
    start=time.monotonic()
    while todo:
        d,depth=todo.popleft()
        if str(d).startswith('\\\\'): continue
        try:
            with os.scandir(d) as entries:
                for item in entries:
                    count+=1
                    if count>40000 or time.monotonic()-start>2.5: return hits,True
                    if item.name.startswith(('.','~$','$')) or item.is_symlink(): continue
                    isdir=item.is_dir(follow_symlinks=False)
                    path=Path(item.path)
                    if isdir:
                        if item.name.lower() in ('node_modules','__pycache__','appdata','windows','program files','program files (x86)','programdata'): continue
                        if getattr(item.stat(follow_symlinks=False),'st_file_attributes',0)&0x400: continue
                        if depth<6: todo.append((path,depth+1))
                    if folder!=isdir or not isdir and path.suffix[1:].lower() not in extensions: continue
                    name=norm(path.name if folder else path.stem)
                    if q and (' '+q+' ') not in (' '+name+' '): continue
                    hits.append((0 if name==q else 1,path))
        except OSError: continue
    return hits,False

class Files:
    def __init__(self):
        self.pending=[]
        self.until=0
    def clear(self):
        self.pending=[]
    def command(self,text):
        s=norm(text)
        if self.pending and time.monotonic()<self.until:
            m=re.fullmatch(r'(?:(?:open|choose|option|number|the) )*(one|two|three|first|second|third|[123])(?: one)?',s)
            if m:
                n=['one','two','three','first','second','third','1','2','3'].index(m[1])%3
                if n>=len(self.pending): return 'Please choose one of the listed numbers.'
                target=self.pending[n]
                self.clear()
                return open_item(*target)
            if s in ('never mind','cancel','none'):
                self.clear()
                return 'Cancelled.'
        self.clear()
        m=re.fullmatch(r'(?:(?:please|can you|could you|would you) )*(?:open|show|find|go to)(?: up)? (?:(?:me|my|the|a) )*(.+?)(?: for me| please)?',s)
        if not m:return
        name=m[1]
        basic=re.sub(r'^(?:folder |directory )| (?:folder|directory)$','',name)
        if basic in DIRS or (basic=='jarvis' and basic!=name):
            return open_item(roots()[basic],True)
        if basic in ('this pc','my computer'):
            os.startfile('shell:MyComputerFolder')
            return 'Opening This PC.'
        drive=re.fullmatch(r'(?:local disk |drive )([a-z])|([a-z]) drive',basic)
        if drive:
            return open_item(Path((drive[1] or drive[2]).upper()+':/'),True)
        if name=='file explorer': return
        scope=re.search(r' (?:from|in|on|under) (?:my |the )?(desktop|documents|downloads|music|pictures|videos|[a-z] drive)(?: folder)?$',name)
        if scope: name=name[:scope.start()]
        folder=bool(re.search(r'\b(folder|directory)\b',name))
        marker=bool(re.search(r'\b(file|folder|directory|document)\b',name))
        kind=None
        if not folder:
            for key in TYPES:
                if re.search(r'(?:^| )'+key+r'(?: file| document)?$|^'+key+r' (?:file |document |called |named )',name):
                    if key in ('word','excel','powerpoint','video','audio','text','image','photo') and name==key: continue
                    kind=key
                    break
        if not (marker or kind or scope):return
        q=re.sub(r'^(?:file|folder|directory|document) (?:called |named )?| (?:file|folder|directory|document)$','',name)
        if kind: q=re.sub(r'^(?:'+kind+r')(?: (?:file|document))? (?:called |named )?|(?:^| )(?:dot )?'+kind+r'$','',q)
        q=q.strip()
        if not q or q in ('file','folder','document','directory'):return 'Please include a file or folder name.'
        dirs=roots()
        if scope:
            loc=scope[1]
            bases=[dirs[loc] if loc in dirs else Path(loc[0].upper()+':/')]
        else:
            bases=list(dict.fromkeys(dirs[k] for k in DIRS))
        hits,partial=find_items(bases,q,folder,set(TYPES[kind].split()) if kind else EXT)
        hits=sorted(set(hits),key=lambda x:(x[0],str(x[1]).lower()))
        if not hits:
            return 'Search limit reached. Try naming the folder.' if partial else 'No matching local item found. Try saying its name and location.'
        if len(hits)==1 and hits[0][0]==0 and not partial: return open_item(hits[0][1],folder)
        self.pending=[(p,folder) for _,p in hits[:3]]
        self.until=time.monotonic()+90
        return 'Choose by number. '+' '.join(f'{i}. {p.name} in {p.parent.name or p.parent.drive}.' for i,(p,_) in enumerate(self.pending,1))
