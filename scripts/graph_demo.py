"""Live, isolated two-PDF GraphRAG smoke demonstration using synthetic fixtures."""
import argparse
import json
import secrets
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate

from backend.app import db
from backend.app.main import create_app, hash_password


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--require-llm',action='store_true')
    parser.add_argument('--extract',action='store_true',help='Also run real LLM candidate extraction; does not auto-approve it')
    parser.add_argument('--evaluate',action='store_true',help='Measure retrieval modes on two labeled synthetic PDF questions')
    parser.add_argument('--output',default='data/graph-demo-results.json')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    data=root/'data';data.mkdir(exist_ok=True)
    run_id=secrets.token_hex(6)
    app=create_app(database_url=f'sqlite:///{data}/graph-demo-{run_id}.db',storage_root=data/f'graph-demo-storage-{run_id}')
    graph=app.state.rag['graph']
    if not graph.health()['ready']:
        raise RuntimeError('Live Neo4j is required: '+str(graph.health()['reason']))
    user_id=secrets.randbelow(900_000_000)+100_000_000
    email=f'graph-demo-{run_id}@example.com'
    password=secrets.token_urlsafe(24)
    with app.state.SessionLocal() as session:
        session.add(db.User(id=user_id,email=email,password_hash=hash_password(password)))
        session.commit()
    client=TestClient(app)
    def call(method,path,**kwargs):
        response=client.request(method,path,**kwargs)
        if response.status_code>=400:
            raise RuntimeError(f'{method} {path}: HTTP {response.status_code}: {response.text[:500]}')
        return response.json()
    token=call('POST','/auth/login',json={'email':email,'password':password})['access_token']
    client.headers['Authorization']='Bearer '+token
    project=call('POST','/projects',json={'name':'Synthetic two-paper GraphRAG smoke'})['id']
    first=call('POST',f'/projects/{project}/sample')
    second_pdf=data/f'graph-demo-second-{run_id}.pdf'
    styles=getSampleStyleSheet()
    SimpleDocTemplate(str(second_pdf),pagesize=A4).build([
        Paragraph('Synthetic Iris Comparison Fixture',styles['Title']),
        Paragraph('This is a synthetic test fixture, not a scientific publication or measured experiment.',styles['BodyText']),
        Paragraph('The synthetic comparison fixture reports that Logistic Regression achieves 92% accuracy on the Iris dataset.',styles['BodyText']),
    ])
    with second_pdf.open('rb') as stream:
        second=call('POST',f'/projects/{project}/papers',files={'file':('synthetic_iris_comparison.pdf',stream,'application/pdf')})
    for paper in (first,second):
        if paper['graph_status']!='indexed':raise RuntimeError(f'Graph indexing failed: {paper["graph_status"]}')
        if paper['vector_status']!='indexed':raise RuntimeError(f'Vector indexing failed: {paper["vector_status"]}')
    view=call('GET',f'/projects/{project}/knowledge-graph')
    if len([node for node in view['nodes'] if node['type']=='Paper'])!=2:
        raise RuntimeError('Expected two persisted Paper nodes')
    query='What accuracy does Logistic Regression report on Iris?'
    retrieved=call('POST',f'/projects/{project}/retrieve',json={'query':query,'mode':'graphrag','top_k':10})
    if 'neo4j' not in retrieved['methods'] or not any(item['relationship_path'] for item in retrieved['evidence']):
        raise RuntimeError('GraphRAG did not return a graph relationship path')
    found_papers={item['paper_id'] for item in retrieved['evidence']}
    if not {first['id'],second['id']} <= found_papers:
        raise RuntimeError('GraphRAG did not retrieve evidence from both synthetic PDFs')
    result={'synthetic_fixture':True,'user_id':user_id,'project_id':project,'paper_ids':[first['id'],second['id']],
            'node_count':len(view['nodes']),'edge_count':len(view['edges']),'retrieval':retrieved}
    if args.evaluate:
        expected={(first['id'],1),(second['id'],1)}
        edges={(edge['from'],edge['to'],edge['type']) for edge in view['edges']}
        result['evaluation']=[]
        for question in (query,'Which dataset is used?'):
            for mode in ('bm25','vector','hybrid','graphrag'):
                observed=call('POST',f'/projects/{project}/retrieve',json={'query':question,'mode':mode,'top_k':10})
                pages=list(dict.fromkeys((item['paper_id'],item['page']) for item in observed['evidence']))
                paths=[edge for item in observed['evidence'] for edge in item['relationship_path']]
                result['evaluation'].append({'question':question,'mode':mode,'expected_pages':sorted(expected),
                    'returned_pages':pages,'recall_at_10':len(set(pages)&expected)/len(expected),
                    'precision_at_10':len(set(pages)&expected)/len(pages) if pages else 0,
                    'evidence_path_correctness':all((edge['from'],edge['to'],edge['type']) in edges for edge in paths) if mode=='graphrag' and paths else None,
                    'retrieval_latency_ms':observed['latency_ms'],'answer_faithfulness':None})
    if args.extract:
        result['candidate_extractions']=[call('POST',f'/papers/{paper["id"]}/extract') for paper in (first,second)]
    if args.require_llm:
        result['chat']=call('POST',f'/projects/{project}/chat',json={'query':query,'mode':'graphrag','top_k':10})
        if not result['chat']['answer']['statements']:
            raise RuntimeError('LLM returned no cited statement')
    output=root/args.output
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2))
    print(json.dumps({'synthetic_fixture':True,'project_id':project,'paper_ids':result['paper_ids'],'node_count':result['node_count'],'edge_count':result['edge_count'],'retrieved_papers':sorted(found_papers),'live_cited_answer':'chat' in result,'candidate_extractions':len(result.get('candidate_extractions',[])),'output':str(output)},indent=2))


if __name__=='__main__':main()
