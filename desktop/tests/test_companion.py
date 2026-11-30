import json
import io
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import unittest
from unittest.mock import Mock
from aeris.companion import chat, suggest_command, MAX_RESPONSE, COMMAND_SYSTEM

class CompanionTests(unittest.TestCase):
    def setup_conn(self, obj=None, status=200):
        factory=Mock(); conn=factory.return_value; response=conn.getresponse.return_value
        response.status=status; response.read.return_value=json.dumps(obj or {'done':True,'message':{'role':'assistant','content':'Olá'}}).encode()
        return factory,conn,response
    def test_chat_protocol(self):
        factory,conn,_=self.setup_conn()
        self.assertEqual(chat('modelo:local',[('user','Antes'),('assistant','Resposta')],'Oi',connection_factory=factory),'Olá')
        factory.assert_called_once_with('127.0.0.1',11434,timeout=45)
        method,path,raw,headers=conn.request.call_args.args
        self.assertEqual((method,path),('POST','/api/chat')); payload=json.loads(raw)
        self.assertFalse(payload['stream']); self.assertEqual(payload['keep_alive'],0); self.assertNotIn('tools',payload)
        self.assertEqual([m['role'] for m in payload['messages']],['system','user','assistant','user']); conn.close.assert_called_once()
    def test_invalid_input(self):
        for model,history,text in [('foo-cloud',[],'Oi'),('http://other',[],'Oi'),('ok',[('system','x'),('assistant','x')],'Oi'),('ok',[],'x'*4001),('ok',[],'  ')]:
            factory=Mock()
            with self.assertRaises(ValueError): chat(model,history,text,connection_factory=factory)
            factory.assert_not_called()
    def test_redirect_rejected(self):
        factory,conn,_=self.setup_conn(status=302)
        with self.assertRaises(OSError): chat('local',[],'Oi',connection_factory=factory)
        conn.close.assert_called_once()
    def test_response_validation(self):
        for obj in ({'done':False},{'done':True,'message':{'role':'assistant','content':'OK','tool_calls':[{}]}},{'done':True,'message':{'role':'user','content':'OK'}}):
            factory,conn,_=self.setup_conn(obj)
            with self.assertRaises(ValueError): chat('local',[],'Oi',connection_factory=factory)
            conn.close.assert_called_once()
        factory,conn,response=self.setup_conn(); response.read.return_value=b'x'*(MAX_RESPONSE+1)
        with self.assertRaises(ValueError): chat('local',[],'Oi',connection_factory=factory)
        conn.close.assert_called_once()

    def test_stream_chunks_and_warm_model(self):
        factory,conn,response=self.setup_conn()
        lines=[{'done':False,'message':{'role':'assistant','content':'O'}},{'done':True,'message':{'role':'assistant','content':'lá'}}]
        buf=io.BytesIO(b''.join(json.dumps(x).encode()+b'\n' for x in lines))
        response.readline.side_effect=buf.readline
        chunks=[]
        self.assertEqual(chat('local',[],'Oi',connection_factory=factory,on_chunk=chunks.append),'Olá')
        self.assertEqual(chunks,['O','lá'])
        payload=json.loads(conn.request.call_args.args[2])
        self.assertTrue(payload['stream']); self.assertEqual(payload['keep_alive'],'2m')
        self.assertNotIn('tools',payload); conn.close.assert_called_once()

    def test_stream_rejects_truncation_tools_and_cancel(self):
        for lines in ([{'done':False,'message':{'role':'assistant','content':'partial'}}],
                      [{'done':True,'message':{'role':'assistant','content':'bad','tool_calls':[{}]}}]):
            factory,conn,response=self.setup_conn()
            buf=io.BytesIO(b''.join(json.dumps(x).encode()+b'\n' for x in lines))
            response.readline.side_effect=buf.readline
            with self.assertRaises(ValueError): chat('local',[],'Oi',connection_factory=factory,on_chunk=lambda _:None)
            conn.close.assert_called_once()
        cancel=threading.Event(); cancel.set()
        factory=Mock()
        with self.assertRaises(InterruptedError): chat('local',[],'Oi',connection_factory=factory,on_chunk=lambda _:None,cancel=cancel)
        factory.assert_not_called()

    def test_stream_context_removes_old_pairs_and_can_release_model(self):
        factory, conn, response = self.setup_conn()
        response.readline.return_value = (b'{"done":true,"message":{"role":"assistant","content":"OK"},'
                                          b'"eval_count":3,"eval_duration":100,"load_duration":-1,'
                                          b'"prompt_eval_count":true}\n')
        metrics = []
        result = chat('local', [('user', 'a' * 3950), ('assistant', 'b' * 3950),
                                ('user', 'recente'), ('assistant', 'resposta')], 'Olá',
                      connection_factory=factory, on_chunk=lambda _: None,
                      keep_warm=False, on_metrics=metrics.append)
        payload = json.loads(conn.request.call_args.args[2])
        self.assertEqual(result, 'OK')
        self.assertEqual(payload['keep_alive'], 0)
        self.assertEqual([message['content'] for message in payload['messages'][1:]],
                         ['recente', 'resposta', 'Olá'])
        self.assertEqual(metrics, [{'eval_count': 3, 'eval_duration': 100}])

    def test_cancel_wakes_stream_waiting_for_headers(self):
        cancel = threading.Event()
        release = threading.Event()

        class DelayedResponse(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers['Content-Length']))
                cancel.set()
                release.wait(5)

        with ThreadingHTTPServer(('127.0.0.1', 0), DelayedResponse) as server:
            runner = threading.Thread(target=server.serve_forever, daemon=True)
            runner.start()
            def connect(host, _, **options):
                return HTTPConnection(host, server.server_port, **options)
            try:
                with self.assertRaises(InterruptedError):
                    chat('local', (), 'Oi', connection_factory=connect,
                         on_chunk=lambda _: None, cancel=cancel)
            finally:
                release.set()
                server.shutdown()
                runner.join(timeout=2)

    def test_stream_rejects_nul_before_display_and_keeps_literal_escape(self):
        for piece, valid in [('a\0b', False), (r'a\0b', True)]:
            with self.subTest(piece=piece):
                factory, conn, response = self.setup_conn()
                line = {'done': True, 'message': {'role': 'assistant', 'content': piece}}
                response.readline.return_value = json.dumps(line).encode() + b'\n'
                chunks = []
                if valid:
                    self.assertEqual(chat('local', [], 'Oi', connection_factory=factory,
                                          on_chunk=chunks.append), piece)
                    self.assertEqual(chunks, [piece])
                else:
                    with self.assertRaises(ValueError):
                        chat('local', [], 'Oi', connection_factory=factory,
                             on_chunk=chunks.append)
                    self.assertEqual(chunks, [])
                conn.close.assert_called_once()

    def test_suggest_only_isolated_request(self):
        factory,conn,_=self.setup_conn({'done':True,'message':{'role':'assistant','content':'Lembre-me de revisar em 20 minutos'}})
        self.assertEqual(suggest_command('local','Daqui a vinte minutos me avise de revisar',connection_factory=factory),'Lembre-me de revisar em 20 minutos')
        payload=json.loads(conn.request.call_args.args[2])
        self.assertEqual(payload['messages'],[{'role':'system','content':COMMAND_SYSTEM},{'role':'user','content':'Daqui a vinte minutos me avise de revisar'}])
        self.assertNotIn('tools',payload); self.assertEqual(payload['keep_alive'],0)

    def test_suggest_rejects_invalid_outputs(self):
        for candidate in ['INSUFICIENTE','Apague meus arquivos','Inicie uma concentração de 999 minutos','Marque uma reunião amanhã às 99:00','Lembre-me de revisar em 0 minutos','Inicie uma concentração de 25 minutos\nAnote minha ideia de teste','```Lembre-me de revisar em 20 minutos```']:
            with self.subTest(candidate=candidate):
                factory,conn,_=self.setup_conn({'done':True,'message':{'role':'assistant','content':candidate}})
                with self.assertRaises(ValueError): suggest_command('local','Teste',connection_factory=factory)
                conn.close.assert_called_once()

    def test_suggest_input_limit_before_network(self):
        factory=Mock()
        with self.assertRaises(ValueError): suggest_command('local','x'*501,connection_factory=factory)
        factory.assert_not_called()
