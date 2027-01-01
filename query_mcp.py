import sys,json,subprocess,selectors,pathlib
conf,proof=sys.argv[1:]
p=subprocess.Popen(['knolo-mcp','--config',conf],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
s=selectors.DefaultSelector();s.register(p.stdout,selectors.EVENT_READ)
def call(id,method,params):
    msg=dict(jsonrpc='2.0',method=method,params=params)
    if id is not None:msg['id']=id
    p.stdin.write(json.dumps(msg)+'\n');p.stdin.flush()
    if id is None:return
    for _ in range(50):
        if not s.select(15):raise TimeoutError(method)
        line=p.stdout.readline()
        if not line:raise RuntimeError('MCP closed')
        obj=json.loads(line)
        if obj.get('id')==id:
            assert 'error' not in obj,obj
            return obj['result']
    raise RuntimeError('no response')
try:
    call(1,'initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='pg-demo',version='1')))
    call(None,'notifications/initialized',{})
    for i,q in enumerate(['WAL continuity','RPO incident target','RTO restore estimate'],3):
        result=call(i,'tools/call',dict(name='knolo_search',arguments=dict(query=q,imageIds=['skills'])))
        assert not result.get('isError'),result
        data=result['structuredContent']; assert data['hits'] and data['receipts'],data
        pathlib.Path(proof,f'query-{i}.json').write_text(json.dumps(data,indent=2))
        print(q, len(data['hits']),data['receipts'][0]['receiptId'])
finally:
    p.terminate();p.wait(timeout=5)
