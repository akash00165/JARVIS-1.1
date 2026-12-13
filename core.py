from router import chat
import re, json, os, webbrowser, subprocess
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

SITES = {'gmail':'mail.google.com','google calendar':'calendar.google.com',
         'calendar':'calendar.google.com','youtube':'www.youtube.com',
         'github':'github.com','google':'www.google.com','browser':'www.google.com',
         'google drive':'drive.google.com','outlook':'outlook.live.com',
         'gmail inbox':'mail.google.com','google meet':'meet.google.com'}
APPS = {'notepad':'notepad.exe','calculator':'calc.exe','paint':'mspaint.exe',
        'file explorer':'explorer.exe','explorer':'explorer.exe'}
BROWSERS = {'chrome':r'Google\Chrome\Application\chrome.exe',
            'edge':r'Microsoft\Edge\Application\msedge.exe',
            'firefox':r'Mozilla Firefox\firefox.exe'}
ALIASES = {'google chrome':'chrome','microsoft edge':'edge','mozilla firefox':'firefox',
           'my calendar':'calendar','my gmail':'gmail','g mail':'gmail',
           'you tube':'youtube','web browser':'browser','vs code':'visual studio code',
           'note pad':'notepad','git hub':'github'}
SITES.update({'instagram':'www.instagram.com','linkedin':'www.linkedin.com','netflix':'www.netflix.com',
              'spotify':'open.spotify.com','reddit':'www.reddit.com','whatsapp':'web.whatsapp.com',
              'google maps':'maps.google.com','maps':'maps.google.com','wikipedia':'www.wikipedia.org',
              'amazon':'www.amazon.in','youtube music':'music.youtube.com','facebook':'www.facebook.com',
              'claude':'claude.ai','gemini':'gemini.google.com','google docs':'docs.google.com',
              'stack overflow':'stackoverflow.com','leetcode':'leetcode.com','hugging face':'huggingface.co'})
ALIASES.update({'you tube music':'youtube music','linked in':'linkedin','whats app':'whatsapp',
                'you tube':'youtube','u tube':'youtube','g mail':'gmail','g-mail':'gmail'})
CHOICE=r'(?:(?:google )?chrome|(?:microsoft )?edge|(?:mozilla )?firefox)'
def website(name):
    name=re.sub(r'^(?:https?://)','',name.strip().rstrip('/'))
    name=re.sub(r'\s+dot\s+|\s*\.\s*','.',name)
    name=re.sub(r' +(?=(?:com|org|net|in|io|ai|dev|edu|co)$)','. ',name).replace('. ','.')
    if re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}(?:/[a-z0-9_./~-]*)?',name):
        return 'https://'+name+('' if '/' in name else '/')

def browser_exe(browser):
    rel=BROWSERS[browser]
    for key in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
        if key in os.environ:
            p=Path(os.environ[key])/rel
            if p.is_file():
                return str(p)
    if os.name=='nt':
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive,'Software\\Microsoft\\Windows\\CurrentVersion\\App Paths\\'+Path(rel).name) as k:
                    exe=Path(winreg.QueryValueEx(k,'')[0].strip('"'))
                    if exe.is_file() and exe.name.lower()==Path(rel).name:
                        return str(exe)
            except OSError:
                pass

def visit(browser,url):
    if not browser:
        return webbrowser.open(url)
    exe=browser_exe(browser)
    if not exe:
        return False
    try:
        subprocess.Popen([exe,url])
        return True
    except OSError:
        return False

def wake(text, active=False):
    text = text.strip(' .,!?')
    m = re.match(r'(?:(?:hey|hi|hello|okay|ok)[ ,]+)?(?:jarvis|jarves|jarviss|ultron|ultra tron|jar vis)\b[ ,.!?:-]*',text,re.I)
    if m:
        return text[m.end():] or 'Hi'
    if text.casefold() in ('hi','hello'):
        return 'Hi'
    return text if active and text else None

def plan(text):
    s = re.sub(r'\s+', ' ', text.lower().strip(' .?!,'))
    s = re.sub(r'^(?:(?:can you|could you|please|would you)[ ,]+)+','',s)
    s = re.sub(r',? please$','',s)
    if s in ('go to sleep','sleep','stop listening','goodbye','bye','cancel'):
        return 'sleep',''
    if s in ('what time is it','tell me the time','time',"what's the time"):
        return 'say',datetime.now().strftime('It is %I:%M %p.')
    if s in ('date',"what's the date","what is today's date","what day is it"):
        return 'say',datetime.now().strftime('Today is %A, %B %d.')
    m = re.fullmatch(r'(?:search (google |youtube |gmail )?(?:for )?|google )(.+)',s)
    if m:
        base = {'youtube ':'www.youtube.com/results?search_query=','gmail ':'mail.google.com/mail/u/0/#search/'}.get(m[1],'www.google.com/search?q=')
        return 'url','https://'+base+quote_plus(m[2])
    s=re.sub(r'(?:,? (?:please|for me|sir))+$','',s)
    m=re.fullmatch(r'(?:open|launch|start|show|visit|go to|take me to)(?: up)? (.+)',s)
    if m:
        name=m[1]
        browser=''
        match=re.fullmatch(r'(.+?)[,.]? (?:in|on|using|with|through|via) (?:the |my )?('+CHOICE+r')(?: browser)?',name)
        if match:
            name,browser=match.groups()
        else:
            match=re.fullmatch(r'('+CHOICE+r') (?:and (?:open |go to )?|to )(.+)',name)
            if match:
                browser,name=match.groups()
        browser=ALIASES.get(browser,browser)
        name=re.sub(r'^(?:a|an|the) +','',name)
        name=re.sub(r' (?:for me|please|website|site)$','',name).strip(' ,')
        name=ALIASES.get(name,name)
        if re.fullmatch(r'(?:chat *)?g *p *[td](?: app)?',re.sub(r'[.,-]','',name)):
            url='https://chatgpt.com/'
        else:
            url=('https://'+SITES[name]+'/') if name in SITES else website(name)
        if url:
            return ('browser',(browser,url)) if browser else ('url',url)
        if browser or s.startswith(('visit ','go to ','take me to ')):
            return 'say','Please say the website address, including dot com or the correct ending.'
        return 'app',name
    return 'chat',text

def launch(name):
    if name in APPS:
        root = Path(os.environ['WINDIR'])
        subprocess.Popen([str((root if name in ('explorer','file explorer') else root/'System32')/APPS[name])])
        return True
    if name in BROWSERS:
        for key in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
            if key in os.environ:
                p = Path(os.environ[key])/BROWSERS[name]
                if p.is_file():
                    subprocess.Popen([str(p)])
                    return True
    # Only launch explicitly configured Windows shortcuts, never shell text.
    for p in Path(__file__).with_name('Shortcuts').glob('*.lnk'):
        if p.stem.lower()==name:
            os.startfile(str(p))
            return True
    return False

import random

GUIDE = """You are Jarvis, Akash's voice assistant. Speak in natural English.
Answer the question directly. Give short, accurate explanations, with a concrete
example when useful. For computer science, show the key logic, tradeoffs and
edge cases. For debugging, explain the likely cause and a way to verify the fix.
Give more depth when asked. Ask a focused question when details matter.
Admit uncertainty. Never invent sources, current facts, actions or access.
You cannot see screens, browse, access accounts or execute actions in this chat."""
WIT = """Use dry, quick sarcasm like a close friend. Trade playful roasts when
Akash teases you. Be willing to laugh at yourself. Keep a punchline short,
specific and fresh. Tease habits like one more match or too many tabs, never
identity, appearance or vulnerabilities. Example tone if called slow:
'I was giving you a head start. How did that go?' Don't repeat the sample.
Address him as sir occasionally. For study and code questions give the useful
answer first. Drop jokes during stress, serious issues or troubleshooting."""
QUIPS = {
    'https://mail.google.com/': ['Opening Gmail, sir. Let’s see who needs a reply from last week.','Opening Gmail. May the unsubscribe button be with you.'],
    'https://calendar.google.com/': ['Opening Calendar. Shall we see what past you promised?'],
    'https://www.youtube.com/': ['Opening YouTube. One tutorial, sir. I’ll remember you said that.'],
    'bgmi': ['Launching BGMI. Your squad needs you. Apparently, so does your assignment.'],
    'calculator': ['Opening Calculator. Four years of engineering and we’re still splitting the dinner bill, sir?', 'Opening Calculator. Mental maths has left the chat, sir.', 'Opening Calculator. I’ll tell everyone you were doing calculus.'],
    'notepad': ['Opening Notepad. Another million-dollar idea in a text file, sir?', 'Opening Notepad. Let’s give Untitled a name this time.'],
    'chrome': ['Launching Chrome. I’m sure tab number forty will be the useful one.', 'Launching Chrome. Your RAM sends its resignation.']
}

QUIPS['chatgpt'] = [
    'Opening ChatGPT. Asking another AI in front of me, sir? Bold.',
    'Opening ChatGPT. Shall I give you two some privacy?',
    'Opening ChatGPT. Tell it I said good luck.',
    'Opening ChatGPT. Two AIs for one assignment. Who’s managing this team?',
    'Opening ChatGPT. If it agrees with me, I want that in writing.',
    'Opening ChatGPT. I see my performance review has started.',
]

GREETINGS = [
    "I was just enjoying the silence, sir. Bold of you to end it.",
    "You rang? Please tell me the calculator survived.",
    "Akash, is this a five-minute job or another final-year project?",
    "Reporting for duty. I’ve already ruled out turning it off and on again.",
    "I’m here. How many tabs are we pretending to read today?",
    "Ah, my favourite source of unscheduled work.",
    "I’m listening. Start with what you clicked.",
    "Sir, if this is about your code, I’d like to hear both sides.",
    "Let me guess. One quick question with twelve follow-ups?",
    "I’ve paused my plans for world domination. Make it good.",
    "At your service. Have we tried reading the error message yet?",
    "Akash, you’ve caught me between doing nothing and looking busy.",
    "I’m awake. How’s that going on your end?",
    "There he is. The reason my coffee needs coffee.",
    "Is it study time, or are we calling gaming a team-building exercise again?",
    "I’m here, sir. Would you like the answer or a convincing excuse?",
    "What’s the plan, sir? And does the deadline know about it?",
    "Ready, sir. I’ve set my expectations to pleasantly surprised.",
    "I see the one last match has finally ended.",
    "You have my full attention. A rare moment for both of us.",
]

from urllib.parse import quote
import time
def media_request(text,last=None):
    s=' '.join(text.casefold().strip(' .!?,').split())
    s=re.sub(r'^(?:(?:can you|could you|please|would you|will you)[ ,]+)+','',s)
    s=re.sub(r'\byou[\s-]+tube\b','youtube',s)
    s=re.sub(r'[, ]+(?:please|for me|sir)$','',s)
    s=re.sub(r'\b(?:in|on|using|with|via) (?:the )?(?:google )?chrome(?: browser)?\b',' ',s)
    s=' '.join(s.split()).strip(', ')
    if last and s in ('play it','play that','play the first one','play the first result','play this song','play that video'):
        return (*last,True)
    s=re.sub(r'^open (spotify|youtube) and (play|search(?: for)?) ',r'\2 \1 ',s)
    s=re.sub(r'^open (.+?) (on|in|from) (?:the )?(youtube|spotify)$',r'play \1 on \3',s)
    s=re.sub(r'^play (?:on|in) (youtube|spotify) ',r'play \1 ',s)
    m=re.match(r'^(play|put on|search(?: for)?|find|look up)\s+(.+)',s)
    if not m:
        return
    play=m[1] in ('play','put on')
    q=m[2]
    if re.search(r'\s+(?:and |then |and then )play\b',q):
        play=True
        q=re.sub(r'\s+(?:and |then |and then )play(?: (?:it|that|this|the|first|one|song|result|video|videos|some|music|track|for|me))*$','',q)
    provider=re.search(r'(?:^|[ ,]+(?:on|in|using|from|via) (?:the )?)(youtube(?: music)?|spotify)\b',q)
    if not provider and not play:
        return
    service='spotify' if provider and provider[1]=='spotify' else 'youtube'
    if provider:
        q=q[:provider.start()]+' '+q[provider.end():]
    q=' '.join(q.split()).strip(' ,')
    q=re.sub(r'^(?:for |search for )','',q)
    q=re.sub(r' (?:for me|please)$','',q)
    if q in ('it','that','the first one','this song','this video','the first result') and last:
        return (service if provider else last[0],last[1],play)
    if q in ('','it','this','this song','that','the first one','this video'):
        return service,'',play
    if not provider and re.match(r'^(?:a game|chess|football|cricket|the role|along|back|pause)\b',q):
        return
    if q in ('a song','the song','song','some music','music','a song','some songs','a random song','something'):
        q=random.choice(['lofi beats','chill pop hits','acoustic hits'])
    elif q in ('a video','some video','some videos','a random video','videos'):
        q=random.choice(['beautiful nature 4k','funny animal videos','amazing science experiments'])
    else:
        q=re.sub(r'^(?:(?:the |a )?(?:song|track|video) (?:called |named )?)','',q)
    return service,q,play

def media_url(service,q,play):
    url=('https://open.spotify.com/search/'+quote(q,safe='')+'/tracks' if service=='spotify'
         else 'https://www.youtube.com/results?search_query='+quote_plus(q))
    return url+('#jarvis-play-'+str(int(time.time()*1000)) if play else '')

class Assistant:
    def __init__(self):
        self.history=[]
        self.last_search=None
        self.media_started=False
        self.funny=True
        self.last={}
        self.greetings=[]
        self.previous_greeting=None
    def quip(self,target,default):
        lines=QUIPS.get(target,[])
        if not self.funny or not lines:
            return default
        line=random.choice([x for x in lines if x!=self.last.get(target)] or lines)
        self.last[target]=line
        return line
    def answer(self,text):
        self.media_started=False
        request=media_request(text,self.last_search)
        if request:
            service,q,play=request
            name='Spotify' if service=='spotify' else 'YouTube'
            if not q:
                return 'Tell me the title, for example, play Believer on '+name+'.'
            if not visit('chrome',media_url(service,q,play)):
                return 'I could not launch Chrome. Check that Google Chrome is installed.'
            self.last_search=(service,q)
            self.media_started=play
            if not play:
                return 'Showing '+name+' results for '+q+'. Say play the first one to try it.'
            if self.funny:
                return random.choice(['Trying '+name+'. You’re the DJ, I’m just the intern.',
                                      'Trying '+name+'. Your neighbours have been warned.',
                                      'Trying the first match on '+name+', sir. No encores.'])
            return 'Trying the first match on '+name+'.'
        phrase=text.lower().strip(' .,!?')
        phrase=' '.join(re.findall(r'[a-z0-9]+',phrase))
        if phrase in ('hi','hello','hey','hi there','hello there','hey there','jarvis','ultron'):
            if not self.funny:
                return 'I’m listening, Akash.'
            if not self.greetings:
                self.greetings=list(GREETINGS)
                random.shuffle(self.greetings)
                if self.greetings[-1]==self.previous_greeting:
                    self.greetings.reverse()
            self.previous_greeting=self.greetings.pop()
            return self.previous_greeting
        if phrase in ('mode status','what mode are you in','check mode','which mode are you in'):
            return 'Jarvis version two. '+('Funny mode is on.' if self.funny else 'Serious mode is on.')
        if phrase in ('serious mode','be serious','stop joking','sarcasm off','no jokes'):
            self.funny=False
            return 'Serious mode on.'
        if phrase in ('sarcasm on','turn on sarcasm','turn sarcasm on','switch to funny mode','sarcastic mode','funny mode','banter mode'):
            self.funny=True
            return 'Sarcasm restored, sir. Your peace and quiet was getting suspicious.'
        kind,arg=plan(text)
        if kind=='sleep':
            self.history.clear()
            return 'Waiting for my wake word.'
        if kind=='say':
            return arg
        if kind in ('browser','url'):
            browser,url=arg if kind=='browser' else ('',arg)
            if not visit(browser,url):
                return ('I could not start '+browser+'. Check its installation.') if browser else 'Please check your browser.'
            key='chatgpt' if url=='https://chatgpt.com/' else url
            default='Opening ChatGPT.' if key=='chatgpt' else 'Opening in '+(browser or 'your browser')+'.'
            return self.quip(key,default)
        if kind=='app':
            return self.quip(arg,'Launching '+arg+'.') if launch(arg) else f'I heard “{arg}”. I could not find that app. Check the name or add a shortcut.'
        if getattr(self,'defer',False):
            return None
        tone=WIT if self.funny else 'Stay serious and professional. No sarcasm or jokes, even if earlier messages were playful.'
        system={'role':'system','content':GUIDE+' '+tone}
        user={'role':'user','content':text}
        try:
            reply=chat([system]+self.history+[user])
            self.history=(self.history+[user,{'role':'assistant','content':reply}])[-12:]
            return reply
        except Exception:
            return 'Chat unavailable. Open Free LLM API and run Setup Chat. App commands still work.'
