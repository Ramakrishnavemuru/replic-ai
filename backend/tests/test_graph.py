import pytest
from types import SimpleNamespace
from backend.app.rag.graph import Graph,GraphUnavailable,canonical
from backend.app.rag.config import Settings
from backend.app.rag.schemas import Extraction, ScientificItem
from backend.app.science import claim_candidates
from backend.tests.test_workflow import client,auth


def test_graph_disabled_and_entity_aliases():
    graph=Graph(Settings(enable_graphrag=False,neo4j_password=''))
    assert not graph.health()['ready']
    with pytest.raises(GraphUnavailable):graph.retrieve('Iris',1,1,[],5)
    assert canonical('Model','LR')==canonical('Model','Logistic Regression')
    assert canonical('Dataset','Iris')!=canonical('Model','Iris')
    assert Graph(Settings(graph_namespace='database-a')).scoped_user(4)=='database-a:4'


def test_wrapped_pdf_claim_retains_dataset_and_literal_provenance():
    page='Logistic Regression reports 92% accuracy on the\nIris dataset.'
    claim=claim_candidates([page])[0]
    assert claim['dataset']=='iris'
    assert claim['text'] in page


def test_source_backed_parameterized_index_and_traversal(monkeypatch):
    settings=Settings(enable_graphrag=True,neo4j_password='test')
    graph=Graph(settings);queries=[]
    class Tx:
        def run(self,query,**params):
            queries.append((query,params));return self
        def consume(self):pass
    monkeypatch.setattr(graph,'write',lambda callback,*args:callback(Tx(),*args))
    paper=SimpleNamespace(id=9,project_id=2,title='Iris study',sha256='sha',storage_path='/safe/paper.pdf')
    page=SimpleNamespace(number=1,text='Logistic Regression reports 95% accuracy on Iris.')
    claim=SimpleNamespace(id=7,text='Logistic Regression reports 95% accuracy on Iris.',page_number=1,reported_value=.95,extraction_method='regex candidate',dataset='iris',model='logistic_regression',metric='accuracy')
    indexed=graph.index(paper,[page],[claim],4,settings)
    assert indexed=={'paper_id':9,'chunks':1,'claims':1}
    assert any('SUPPORTED_BY' in q for q,_ in queries)
    assert all('$' in q for q,_ in queries if 'CREATE CONSTRAINT' not in q)
    assert all('95%' not in q for q,_ in queries)
    records=[{'id':'chunk-1','paper_id':9,'page':1,'text':page.text,'location':'/papers/9/file#page=1','claim_key':'claim:4:7','claim_text':claim.text,'path':[{'from':'claim:4:7','to':'4:2:Dataset:iris','type':'REFERENCES_DATASET'}],'score':2}]
    monkeypatch.setattr(graph,'read',lambda query,**params:(queries.append((query,params)) or ([] if 'AS entity_key' in query else records)))
    found=graph.retrieve('Which Iris dataset?',4,2,[9],5)
    assert found[0]['evidence'].paper_id==9 and found[0]['path']
    assert queries[-1][1]['user']==4 and queries[-1][1]['project']==2 and queries[-1][1]['papers']==[9]
    monkeypatch.setattr(graph,'write',lambda callback,*args:callback(Tx(),*args))
    graph.delete_paper(4,2,9)
    assert any('DETACH DELETE r' in q for q,_ in queries)
    assert any('DETACH DELETE e' in q for q,_ in queries)
    assert all(p.get('user')==4 and p.get('project')==2 for q,p in queries if 'DETACH DELETE' in q)


def test_graph_api_owner_and_unavailable(tmp_path,monkeypatch):
    monkeypatch.setenv('ENABLE_GRAPHRAG','false')
    c=client(tmp_path);h=auth(c,'graph-owner@example.com');other=auth(c,'graph-other@example.com')
    project=c.post('/projects',headers=h,json={'name':'graph'}).json()['id']
    paper=c.post(f'/projects/{project}/sample',headers=h).json()['id']
    assert c.get(f'/projects/{project}/knowledge-graph',headers=other).status_code==404
    assert c.get(f'/papers/{paper}/knowledge-graph',headers=other).status_code==404
    assert c.get(f'/papers/{paper}/pages/1',headers=other).status_code==404
    assert 'synthetic' in c.get(f'/papers/{paper}/pages/1',headers=h).json()['text'].lower()
    assert c.get(f'/projects/{project}/graph-entities/claim:1:1',headers=other).status_code==404
    assert c.post(f'/papers/{paper}/graph-index',headers=other).status_code==404
    assert c.post(f'/projects/{project}/retrieve',headers=h,json={'query':'Iris','mode':'graphrag'}).status_code==503


def test_reviewed_extraction_requires_literal_chunk_evidence(monkeypatch):
    settings=Settings(enable_graphrag=True,neo4j_password='test')
    graph=Graph(settings);queries=[]
    class Tx:
        def run(self,query,**params):
            queries.append((query,params));return self
        def consume(self):pass
    monkeypatch.setattr(graph,'write',lambda callback,*args:callback(Tx(),*args))
    paper=SimpleNamespace(id=9,project_id=2,title='Iris study',sha256='sha')
    page=SimpleNamespace(number=1,text='This paper uses the Iris dataset for a classification experiment.')
    extraction=Extraction(items=[ScientificItem(category='dataset',text='Iris dataset',page=1,quote='uses the Iris dataset')])
    result=graph.index_extraction(paper,[page],extraction,4,settings)
    assert result=={'indexed':1,'skipped_without_chunk':0}
    assert any('USES_DATASET' in q and 'MENTIONED_IN' in q and p['quote']=='uses the Iris dataset' for q,p in queries)
    assert any('DELETE r' in q and 'USES_DATASET' in q for q,_ in queries)
    assert all('Iris dataset' not in q for q,_ in queries)
    bad=Extraction(items=[ScientificItem(category='dataset',text='Iris dataset',page=1,quote='fabricated source quote')])
    with pytest.raises(ValueError):graph.index_extraction(paper,[page],bad,4,settings)
