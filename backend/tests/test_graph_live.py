"""Opt-in integration test: requires a disposable or trusted local Neo4j instance."""
import os
import secrets
from types import SimpleNamespace

import pytest

from backend.app.rag.config import Settings
from backend.app.rag.graph import Graph
from backend.app.rag.schemas import Extraction, ScientificItem


@pytest.mark.skipif(os.getenv('RUN_NEO4J_INTEGRATION') != '1', reason='Live Neo4j integration was not requested')
def test_live_graph_persistence_traversal_and_cleanup():
    settings=Settings(enable_graphrag=True,graph_namespace='live-test-'+secrets.token_hex(8))
    graph=Graph(settings)
    assert graph.health()['ready'], graph.health()['reason']
    owner=secrets.randbelow(900_000_000)+100_000_000
    project=owner
    other_database=Graph(settings.model_copy(update={'graph_namespace':'other-test-'+secrets.token_hex(8)}))
    paper=SimpleNamespace(id=owner,project_id=project,title='Synthetic Iris research fixture',sha256='synthetic-test-sha')
    page=SimpleNamespace(number=1,text='Logistic Regression reports 95% accuracy on Iris. This paper uses the Iris dataset.')
    claim=SimpleNamespace(id=owner,text='Logistic Regression reports 95% accuracy on Iris.',page_number=1,reported_value=.95,extraction_method='synthetic test candidate',dataset='Iris',model='Logistic Regression',metric='accuracy')
    try:
        first=graph.index(paper,[page],[claim],owner,settings)
        second=graph.index(paper,[page],[claim],owner,settings)
        assert first==second
        reviewed=Extraction(items=[ScientificItem(category='dataset',text='Iris dataset',page=1,quote='uses the Iris dataset')])
        assert graph.index_extraction(paper,[page],reviewed,owner,settings)['indexed']==1
        nodes=graph.project_graph(owner,project)
        assert any(n['type']=='Claim' for n in nodes['nodes'])
        assert len({n['id'] for n in nodes['nodes']})==len(nodes['nodes'])
        found=graph.retrieve('Iris accuracy',owner,project,[paper.id],5)
        assert found and found[0]['evidence'].page==1
        assert found[0]['path']
        assert graph.retrieve('Iris accuracy',owner+1,project,[paper.id],5)==[]
        assert other_database.project_graph(owner,project)['nodes']==[]
        other_database.index(paper,[page],[claim],owner,settings)
        assert graph.retrieve('Iris accuracy',owner,project,[paper.id],5)
        assert other_database.retrieve('Iris accuracy',owner,project,[paper.id],5)
        # Synthetic stored run verifies traversal only, not real model execution.
        experiment=SimpleNamespace(id=owner,project_id=project,plan_json='{"objective":"synthetic test"}',status='completed')
        run=SimpleNamespace(id=owner,metrics_json='{"accuracy":0.91}',status='completed')
        graph.index_experiment(experiment,claim,paper,[run],owner)
        observed=graph.retrieve('Which experiments tested this claim?',owner,project,[paper.id],5)
        assert any(e.get('type')=='Result' and e.get('value')==0.91 for e in observed[0]['entities'])
        assert {'TESTS_CLAIM','PRODUCES_RESULT'} <= {edge['type'] for edge in observed[0]['path']}
        detail=graph.entity(owner,project,f'claim:{settings.graph_namespace}:{owner}:{claim.id}')
        assert detail and detail['type']=='Claim'
        dataset=next(n for n in nodes['nodes'] if n['type']=='Dataset')
        dataset_detail=graph.entity(owner,project,dataset['id'])
        assert any(edge['type']=='MENTIONED_IN' for edge in dataset_detail['relationships'])
        assert any(edge['type']=='USES_DATASET' for edge in nodes['edges'])
    finally:
        graph.delete_project(owner,project)
        other_database.delete_project(owner,project)
    assert graph.project_graph(owner,project)['nodes']==[]


@pytest.mark.skipif(os.getenv('RUN_NEO4J_INTEGRATION') != '1', reason='Live Neo4j integration was not requested')
def test_reviewed_evidence_without_numeric_claim():
    settings=Settings(enable_graphrag=True,graph_namespace='reviewed-'+secrets.token_hex(8))
    graph=Graph(settings)
    paper=SimpleNamespace(id=1,project_id=1,title='Methods only',sha256='methods-fixture')
    page=SimpleNamespace(number=1,text='The study uses the Iris dataset with stratified sampling.')
    extraction=Extraction(items=[ScientificItem(category='dataset',text='Iris dataset',page=1,quote='uses the Iris dataset')])
    try:
        graph.index(paper,[page],[],1,settings)
        assert graph.retrieve('Which dataset is used?',1,1,[],5)==[]
        graph.index_extraction(paper,[page],extraction,1,settings)
        graph.index_extraction(paper,[page],extraction,1,settings)
        hits=graph.retrieve('Which dataset is used?',1,1,[],5)
        assert len(hits)==1
        assert hits[0]['evidence'].text==page.text
        assert {e['type'] for e in hits[0]['path']}=={'USES_DATASET','MENTIONED_IN'}
        assert graph.retrieve('Which dataset is used?',2,1,[],5)==[]
        assert graph.retrieve('Which dataset is used?',1,2,[],5)==[]
        assert graph.retrieve('Which dataset is used?',1,1,[2],5)==[]
    finally:
        graph.delete_project(1,1)


@pytest.mark.skipif(os.getenv('RUN_NEO4J_INTEGRATION') != '1', reason='Live Neo4j integration was not requested')
def test_cross_paper_alias_retrieval_and_review_correction():
    settings=Settings(enable_graphrag=True,graph_namespace='aliases-'+secrets.token_hex(8))
    graph=Graph(settings)
    assert graph.health()['ready']
    papers=[SimpleNamespace(id=i,project_id=1,title=f'Synthetic architecture {i}',sha256=f'architecture-{i}') for i in (1,2)]
    pages=[SimpleNamespace(number=1,text=t) for t in ('We evaluate CNN using stratified sampling.','We evaluate a Convolutional Neural Network and a recurrent network.')]
    names=['CNN','Convolutional Neural Network']
    try:
        for paper,page,name in zip(papers,pages,names):
            graph.index(paper,[page],[],1,settings)
            graph.index_extraction(paper,[page],Extraction(items=[ScientificItem(category='architecture',text=name,page=1,quote=page.text)]),1,settings)
        hits=graph.retrieve('Which papers use CNN architecture?',1,1,[],10)
        assert {h['evidence'].paper_id for h in hits}=={1,2}
        models=[n for n in graph.project_graph(1,1)['nodes'] if n['type']=='Model']
        assert len(models)==1
        assert all({e['type'] for e in h['path']}=={'PROPOSES_MODEL','MENTIONED_IN'} for h in hits)
        # A reviewed correction must remove the old paper/entity evidence edge.
        graph.index_extraction(papers[1],[pages[1]],Extraction(items=[ScientificItem(category='architecture',text='recurrent network',page=1,quote='recurrent network')]),1,settings)
        model=graph.entity(1,1,models[0]['id'])
        assert sum(e['type']=='MENTIONED_IN' for e in model['relationships'])==1
        assert graph.retrieve('Which papers use CNN architecture?',2,1,[],10)==[]
    finally:
        graph.delete_project(1,1)
