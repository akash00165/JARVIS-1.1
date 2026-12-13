import unittest, io, json
from unittest.mock import patch
from core import Assistant, wake, plan, launch

class Tests(unittest.TestCase):
    def test_wake(self):
        for s in ['Hey Jarvis, open Gmail.', 'Ultron! open Gmail','Jarvis open Gmail']:
            self.assertEqual(wake(s),'open Gmail')
        self.assertEqual(wake('Jarvis?'),'')
        for s in ['open Gmail','about Jarvis','Jarvison','']:
            self.assertIsNone(wake(s))
        self.assertEqual(wake('open Gmail',True),'open Gmail')
    def test_urls(self):
        self.assertEqual(plan('Could you please open my Gmail?'),('url','https://mail.google.com/'))
        self.assertEqual(plan('Open Google Calendar')[1],'https://calendar.google.com/')
        self.assertEqual(plan('search YouTube for C++')[1],'https://www.youtube.com/results?search_query=c%2B%2B')
        self.assertEqual(plan('open Google Chrome'),('app','chrome'))
    def test_untrusted(self):
        self.assertFalse(launch('cmd & echo test'))
        self.assertEqual(plan('send my emails')[0],'chat')
    @patch('core.webbrowser.open',return_value=True)
    def test_browser(self,op):
        Assistant().answer('open gmail')
        op.assert_called_once_with('https://mail.google.com/')
    @patch('core.chat',side_effect=OSError())
    def test_missing(self,_):
        self.assertIn('unavailable',Assistant().answer('Hello'))
    @patch('core.chat')
    def test_memory(self,request):
        a=Assistant()
        request.return_value='Hi'
        self.assertEqual(a.answer('Hello'),'Hi')
        a.answer('Why?')
        self.assertEqual(len(request.call_args.args[0]),4)
        a.answer('go to sleep')
        self.assertFalse(a.history)
    def test_audio(self):
        import numpy as np
        from assistant import capture
        class Audio:
            def query_devices(self,*a): return {'default_samplerate':48000}
            def InputStream(self,**kw): return self
            def __enter__(self): self.i=0; return self
            def __exit__(self,*a): pass
            def read(self,n):
                self.i+=1
                return np.full((n,1),.1 if 5<=self.i<=11 else 0),False
        self.assertEqual(len(capture(Audio(),np,None)),26*800)
        self.assertEqual(len(capture(Audio(),np,None,True)),80000)
    def test_router(self):
        import router, threading
        from http.server import HTTPServer, BaseHTTPRequestHandler
        seen=[]
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append((self.path,self.headers['Authorization'],json.loads(self.rfile.read(int(self.headers['Content-Length'])))['model']))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"OK"}}]}')
        with HTTPServer(('127.0.0.1',0),Handler) as s:
            threading.Thread(target=s.handle_request,daemon=True).start()
            self.assertEqual(router.chat([],['http://127.0.0.1:%s/v1'%s.server_port,'auto','dummy']),'OK')
        self.assertEqual(seen,[('/v1/chat/completions','Bearer dummy','auto')])
    def test_external(self):
        from router import chat
        with self.assertRaises(ValueError):
            chat([],['http://example.com:3001/v1','auto','dummy'])
