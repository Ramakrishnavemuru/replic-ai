"""Real persisted semantic retrieval + optional live provider smoke/evaluation."""
import argparse
import json
import sys
import uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from backend.app.main import create_app


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--require-llm',action='store_true')
    parser.add_argument('--evaluate',action='store_true')
    parser.add_argument('--output',default='data/rag-demo-results.json')
    args=parser.parse_args()
    app=create_app(); c=TestClient(app)
    def call(method,path,**kwargs):
        r=c.request(method,path,**kwargs)
        assert r.status_code<400,(path,r.status_code,r.text)
        return r.json()
    account={'email':f'rag-{uuid.uuid4().hex[:10]}@example.com','password':'rag demonstration password'}
    call('POST','/auth/register',json=account)
    token=call('POST','/auth/login',json=account)['access_token'];c.headers['Authorization']='Bearer '+token
    project=call('POST','/projects',json={'name':'RAG smoke test'})['id']
    paper=call('POST',f'/projects/{project}/sample')['id']
    indexed=call('POST',f'/papers/{paper}/index')
    results={'project_id':project,'paper_id':paper,'index':indexed,'retrieval':{}}
    for mode in ['bm25','vector','hybrid']:
        result=call('POST',f'/projects/{project}/retrieve',json={'query':'What accuracy is reported for Iris?','mode':mode})
        assert result['evidence'] and result['evidence'][0]['paper_id']==paper
        results['retrieval'][mode]=result
    status=call('GET','/ai/status?probe=true');results['status']=status
    if args.require_llm or status['llm']['configured']:
        results['chat']=call('POST',f'/projects/{project}/chat',json={'query':'What accuracy is reported for Iris?','mode':'hybrid'})
        assert results['chat']['answer']['statements'],results['chat']
        results['extraction']=call('POST',f'/papers/{paper}/extract')
    if args.evaluate:results['evaluation']=call('POST',f'/projects/{project}/evaluations')
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps(results,indent=2))
    print(json.dumps({'project_id':project,'paper_id':paper,'indexed_chunks':indexed['chunks'],'modes':list(results['retrieval']),'live_answer':'chat' in results,'output':args.output},indent=2))

if __name__=='__main__':main()
