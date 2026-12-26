"""Source-backed Neo4j graph. All Cypher is fixed and parameterized."""
import re
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError, ServiceUnavailable
from .index import chunks
from .schemas import Evidence


class GraphUnavailable(RuntimeError): pass


def canonical(kind, name):
    value = re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    aliases = {
        'Model': {'lr':'logistic-regression','cnn':'convolutional-neural-network','convolutional-network':'convolutional-neural-network'},
        'Dataset': {'iris-dataset':'iris'},
        'Metric': {'f1-score':'f1'},
    }.get(kind, {})
    return f'{kind}:{aliases.get(value,value)}'


CONSTRAINTS = [f'CREATE CONSTRAINT {label.lower()}_key IF NOT EXISTS FOR (n:{label}) REQUIRE n.key IS UNIQUE' for label in ('Paper','Claim','Dataset','Model','Metric','DocumentChunk','Experiment','Result','Methodology')]


class Graph:
    def __init__(self, settings):
        self.settings=settings
        self.driver=None

    def scoped_user(self,user_id):
        return f'{self.settings.graph_namespace}:{user_id}' if self.settings.graph_namespace else user_id

    def chunk_key(self,source_id):
        return f'{self.settings.graph_namespace}:{source_id}' if self.settings.graph_namespace else source_id

    def connect(self):
        s=self.settings
        if not s.enable_graphrag: raise GraphUnavailable('GraphRAG is disabled')
        if not s.neo4j_password: raise GraphUnavailable('NEO4J_PASSWORD is required')
        if self.driver is None:
            try:
                self.driver=GraphDatabase.driver(s.neo4j_uri,auth=(s.neo4j_username,s.neo4j_password),max_connection_pool_size=20,connection_timeout=5,max_transaction_retry_time=10)
                self.driver.verify_connectivity()
            except Exception as exc:
                self.driver=None
                raise GraphUnavailable('Neo4j connection unavailable') from exc
        return self.driver

    def health(self):
        try: self.connect();return {'ready':True,'reason':None}
        except GraphUnavailable as exc:return {'ready':False,'reason':str(exc)}

    def read(self, query, **params):
        try:
            with self.connect().session(database=self.settings.neo4j_database) as session:
                return session.execute_read(lambda tx:[dict(r) for r in tx.run(query,**params)])
        except (Neo4jError,ServiceUnavailable) as exc: raise GraphUnavailable('Neo4j query failed') from exc

    def write(self, callback, *args):
        try:
            with self.connect().session(database=self.settings.neo4j_database) as session:
                return session.execute_write(callback,*args)
        except (Neo4jError,ServiceUnavailable) as exc: raise GraphUnavailable('Neo4j write failed') from exc

    def initialize(self):
        for query in CONSTRAINTS:self.write(lambda tx,q:tx.run(q).consume(),query)

    def index(self, paper, pages, claims, user_id, settings):
        self.initialize()
        rows=chunks(paper,pages,user_id,settings)
        user_id=self.scoped_user(user_id)
        def save(tx):
            base={'user':user_id,'project':paper.project_id,'paper':paper.id,'title':paper.title,'sha':paper.sha256}
            tx.run('MERGE (p:Paper {key:$key}) SET p.user_id=$user,p.project_id=$project,p.paper_id=$paper,p.title=$title,p.sha256=$sha',key=f'paper:{user_id}:{paper.id}',**base).consume()
            tx.run('MATCH (p:Paper {key:$paper_key,user_id:$user,project_id:$project})-[:HAS_CHUNK]->(d:DocumentChunk) WHERE NOT d.key IN $keys DETACH DELETE d',paper_key=f'paper:{user_id}:{paper.id}',user=user_id,project=paper.project_id,keys=[self.chunk_key(row['id']) for row in rows]).consume()
            for row in rows:
                meta=row['metadata']
                tx.run('MATCH (p:Paper {key:$paper_key}) MERGE (c:DocumentChunk {key:$key}) SET c.source_id=$source_id,c.user_id=$user,c.project_id=$project,c.paper_id=$paper,c.page=$page,c.text=$text,c.location=$location MERGE (p)-[:HAS_CHUNK]->(c)',paper_key=f'paper:{user_id}:{paper.id}',key=self.chunk_key(row['id']),source_id=row['id'],user=user_id,project=paper.project_id,paper=paper.id,page=meta['page'],text=row['text'],location=meta['location']).consume()
            for claim in claims:
                claim_key=f'claim:{user_id}:{claim.id}'
                tx.run('MATCH (p:Paper {key:$paper_key}) MERGE (c:Claim {key:$key}) SET c.user_id=$user,c.project_id=$project,c.paper_id=$paper,c.claim_id=$claim_id,c.text=$text,c.page=$page,c.reported_value=$value,c.extraction_method=$method MERGE (p)-[:HAS_CLAIM]->(c)',paper_key=f'paper:{user_id}:{paper.id}',key=claim_key,user=user_id,project=paper.project_id,paper=paper.id,claim_id=claim.id,text=claim.text,page=claim.page_number,value=claim.reported_value,method=claim.extraction_method).consume()
                tx.run('MATCH (c:Claim {key:$key,user_id:$user,project_id:$project})-[r:SUPPORTED_BY|REFERENCES_DATASET|EVALUATES_MODEL|REPORTS_METRIC]->() DELETE r',key=claim_key,user=user_id,project=paper.project_id).consume()
                for label,rel,name in [('Dataset','REFERENCES_DATASET',claim.dataset),('Model','EVALUATES_MODEL',claim.model),('Metric','REPORTS_METRIC',claim.metric)]:
                    if not name:continue
                    entity_key=f'{user_id}:{paper.project_id}:{canonical(label,name)}'
                    # Labels/relationship types are from this fixed allowlist only.
                    tx.run(f'MATCH (c:Claim {{key:$claim_key}}) MERGE (e:{label} {{key:$key}}) SET e.user_id=$user,e.project_id=$project,e.name=$name MERGE (c)-[:{rel}]->(e)',claim_key=claim_key,key=entity_key,user=user_id,project=paper.project_id,name=name).consume()
                for row in rows:
                    if row['metadata']['page']==claim.page_number and claim.text in row['text']:
                        tx.run('MATCH (c:Claim {key:$claim_key}),(d:DocumentChunk {key:$chunk_key}) MERGE (c)-[:SUPPORTED_BY]->(d)',claim_key=claim_key,chunk_key=self.chunk_key(row['id'])).consume()
            tx.run('MATCH (e) WHERE e.user_id=$user AND e.project_id=$project AND (e:Dataset OR e:Model OR e:Metric) AND NOT EXISTS { MATCH ()-->(e) } DETACH DELETE e',user=user_id,project=paper.project_id).consume()
        self.write(save)
        return {'paper_id':paper.id,'chunks':len(rows),'claims':len(claims)}

    def index_extraction(self,paper,pages,extraction,user_id,settings):
        """Persist only human-reviewed, literal page-backed extraction items."""
        from .documents import validate_extraction
        validate_extraction(extraction,pages)
        rows=chunks(paper,pages,user_id,settings)
        user_id=self.scoped_user(user_id)
        mapping={'dataset':('Dataset','USES_DATASET'),'algorithm':('Model','PROPOSES_MODEL'),'architecture':('Model','PROPOSES_MODEL'),'methodology':('Methodology','USES_METHOD')}
        supported=[]
        for item in extraction.items:
            if item.category not in mapping: continue
            source=next((r for r in rows if r['metadata']['page']==item.page and item.quote in r['text']),None)
            if source is None: continue
            label,relation=mapping[item.category]
            stable=canonical(label,item.text)
            key=f'{user_id}:{paper.project_id}:{stable}' if label!='Methodology' else f'{user_id}:{paper.project_id}:{paper.id}:{stable}'
            supported.append((item,label,relation,key,self.chunk_key(source['id'])))
        def save(tx):
            tx.run('MATCH (p:Paper {key:$paper_key,user_id:$user,project_id:$project})-[r:USES_DATASET|PROPOSES_MODEL|USES_METHOD]->() DELETE r',paper_key=f'paper:{user_id}:{paper.id}',user=user_id,project=paper.project_id).consume()
            tx.run('MATCH (e)-[r:MENTIONED_IN]->(d:DocumentChunk {paper_id:$paper,user_id:$user,project_id:$project}) WHERE e.user_id=$user AND e.project_id=$project DELETE r',paper=paper.id,user=user_id,project=paper.project_id).consume()
            for item,label,relation,key,chunk_key in supported:
                tx.run(f'MATCH (p:Paper {{key:$paper_key,user_id:$user,project_id:$project}}),(d:DocumentChunk {{key:$chunk_key,user_id:$user,project_id:$project}}) MERGE (e:{label} {{key:$key}}) SET e.user_id=$user,e.project_id=$project,e.name=$name,e.review_status=$review_status MERGE (p)-[:{relation}]->(e) MERGE (e)-[r:MENTIONED_IN]->(d) SET r.quote=$quote,r.page=$page,r.review_status=$review_status',paper_key=f'paper:{user_id}:{paper.id}',chunk_key=chunk_key,user=user_id,project=paper.project_id,key=key,name=item.text,review_status='human reviewed',quote=item.quote,page=item.page).consume()
            tx.run('MATCH (e) WHERE e.user_id=$user AND e.project_id=$project AND (e:Dataset OR e:Model OR e:Methodology) AND NOT EXISTS { MATCH ()-->(e) } DETACH DELETE e',user=user_id,project=paper.project_id).consume()
        self.write(save)
        return {'indexed':len(supported),'skipped_without_chunk':sum(1 for i in extraction.items if i.category in mapping)-len(supported)}

    def index_experiment(self, experiment, claim, paper, runs, user_id):
        import json
        user_id=self.scoped_user(user_id)
        plan=json.loads(experiment.plan_json)
        def save(tx):
            key=f'experiment:{user_id}:{experiment.id}'
            tx.run('MERGE (e:Experiment {key:$key}) SET e.user_id=$user,e.project_id=$project,e.experiment_id=$id,e.objective=$objective,e.status=$status WITH e MATCH (c:Claim {key:$claim_key}) MERGE (e)-[:TESTS_CLAIM]->(c)',key=key,user=user_id,project=experiment.project_id,id=experiment.id,objective=plan.get('objective',''),status=experiment.status,claim_key=f'claim:{user_id}:{claim.id}').consume()
            for run in runs:
                if not run.metrics_json: continue
                metrics=json.loads(run.metrics_json)
                for metric in ('accuracy','f1'):
                    value=metrics.get(metric)
                    if type(value) not in (int,float): continue
                    result_key=f'result:{user_id}:{run.id}:{metric}'
                    metric_key=f'{user_id}:{experiment.project_id}:{canonical("Metric",metric)}'
                    tx.run('MATCH (e:Experiment {key:$experiment_key}) MERGE (r:Result {key:$result_key}) SET r.user_id=$user,r.project_id=$project,r.run_id=$run_id,r.metric=$metric,r.value=$value,r.status=$status MERGE (e)-[:PRODUCES_RESULT]->(r) MERGE (m:Metric {key:$metric_key}) SET m.user_id=$user,m.project_id=$project,m.name=$metric MERGE (r)-[:MEASURES]->(m)',experiment_key=key,result_key=result_key,user=user_id,project=experiment.project_id,run_id=run.id,metric=metric,value=value,status=run.status,metric_key=metric_key).consume()
        self.write(save)

    def delete_paper(self,user_id,project_id,paper_id):
        user_id=self.scoped_user(user_id)
        self.write(lambda tx:tx.run('MATCH (p:Paper {key:$key,user_id:$user,project_id:$project})-[:HAS_CLAIM]->(c:Claim)<-[:TESTS_CLAIM]-(e:Experiment {user_id:$user,project_id:$project})-[:PRODUCES_RESULT]->(r:Result {user_id:$user,project_id:$project}) DETACH DELETE r',key=f'paper:{user_id}:{paper_id}',user=user_id,project=project_id).consume())
        self.write(lambda tx:tx.run('MATCH (p:Paper {key:$key,user_id:$user,project_id:$project})-[:HAS_CLAIM]->(c:Claim)<-[:TESTS_CLAIM]-(e:Experiment {user_id:$user,project_id:$project}) DETACH DELETE e',key=f'paper:{user_id}:{paper_id}',user=user_id,project=project_id).consume())
        self.write(lambda tx:tx.run('MATCH (p:Paper {key:$key,user_id:$user,project_id:$project}) OPTIONAL MATCH (p)-[:HAS_CLAIM|HAS_CHUNK]->(x) DETACH DELETE p,x',key=f'paper:{user_id}:{paper_id}',user=user_id,project=project_id).consume())
        self.write(lambda tx:tx.run('MATCH (n) WHERE n.user_id=$user AND n.project_id=$project AND (n:Dataset OR n:Model OR n:Metric OR n:Methodology) AND NOT EXISTS { MATCH ()-->(n) } DETACH DELETE n',user=user_id,project=project_id).consume())

    def delete_project(self,user_id,project_id):
        user_id=self.scoped_user(user_id)
        self.write(lambda tx:tx.run('MATCH (n) WHERE n.user_id=$user AND n.project_id=$project DETACH DELETE n',user=user_id,project=project_id).consume())

    def project_graph(self,user_id,project_id,limit=200):
        user_id=self.scoped_user(user_id)
        rows=self.read('MATCH (n) WHERE n.user_id=$user AND n.project_id=$project AND NOT n:ResearchEntity WITH n ORDER BY n.key LIMIT $limit OPTIONAL MATCH (n)-[r]->(m) WHERE m.user_id=$user AND m.project_id=$project RETURN n.key AS id,labels(n)[0] AS type,coalesce(n.title,n.name,n.text,n.key) AS label,properties(n) AS properties,collect(DISTINCT CASE WHEN r IS NULL THEN null ELSE {from:n.key,to:m.key,type:type(r)} END) AS edges',user=user_id,project=project_id,limit=min(limit,500))
        return {'nodes':[{'id':r['id'],'type':r['type'],'label':r['label'],'properties':r['properties']} for r in rows], 'edges':list({(e['from'],e['to'],e['type']):e for r in rows for e in r['edges'] if e}.values())}

    def entity(self,user_id,project_id,key):
        user_id=self.scoped_user(user_id)
        rows=self.read('MATCH (n {key:$key,user_id:$user,project_id:$project}) OPTIONAL MATCH (n)-[r]-(m) WHERE m.user_id=$user AND m.project_id=$project RETURN n.key AS id,labels(n)[0] AS type,properties(n) AS properties,collect(DISTINCT CASE WHEN r IS NULL THEN null ELSE {from:startNode(r).key,to:endNode(r).key,type:type(r),neighbor:m.key} END) AS relationships',key=key,user=user_id,project=project_id)
        if not rows:return None
        row=rows[0]
        return {'id':row['id'],'type':row['type'],'properties':row['properties'],'relationships':[r for r in row['relationships'] if r]}

    def paper_graph(self,user_id,project_id,paper_id,limit=200):
        user_id=self.scoped_user(user_id)
        rows=self.read('MATCH (p:Paper {key:$key,user_id:$user,project_id:$project}) OPTIONAL MATCH (p)-[:HAS_CLAIM|HAS_CHUNK]->(n) WHERE n.user_id=$user AND n.project_id=$project WITH p,collect(n)[0..$limit] AS related UNWIND [p]+related AS node OPTIONAL MATCH (node)-[r]->(m) WHERE m.user_id=$user AND m.project_id=$project RETURN node.key AS id,labels(node)[0] AS type,coalesce(node.title,node.name,node.text,node.key) AS label,properties(node) AS properties,collect(DISTINCT CASE WHEN r IS NULL THEN null ELSE {from:node.key,to:m.key,type:type(r)} END) AS edges',key=f'paper:{user_id}:{paper_id}',user=user_id,project=project_id,limit=min(limit,500))
        return {'nodes':[{'id':r['id'],'type':r['type'],'label':r['label'],'properties':r['properties']} for r in rows], 'edges':list({(e['from'],e['to'],e['type']):e for r in rows for e in r['edges'] if e}.values())}

    def retrieve(self,query,user_id,project_id,paper_ids,top_k):
        user_id=self.scoped_user(user_id)
        words=re.findall(r'[a-z0-9]+',query.lower())
        stop={'which','what','where','how','does','did','were','was','are','the','this','that','paper','papers','used','use','using','for','with','from','and','claim','claims','dataset','datasets','model','models','architecture','method','methodology','experiment','experiments','tested','test','result','results','reported','proposed'}
        tokens=[t for t in words if len(t)>2 and t not in stop][:15]
        intent=[]
        if {'experiment','experiments','result','results','observed'} & set(words): intent=['TESTS_CLAIM']
        elif {'dataset','datasets'} & set(words): intent=['REFERENCES_DATASET','USES_DATASET']
        elif {'model','models','architecture','architectures'} & set(words): intent=['EVALUATES_MODEL','PROPOSES_MODEL']
        elif {'method','methodology','training','preprocessing'} & set(words): intent=['USES_METHOD']
        if not tokens and not intent:return []
        cypher='''MATCH (p:Paper {user_id:$user,project_id:$project})-[:HAS_CLAIM]->(c:Claim {user_id:$user,project_id:$project})-[:SUPPORTED_BY]->(d:DocumentChunk {user_id:$user,project_id:$project})
        WHERE ($papers=[] OR d.paper_id IN $papers)
          AND ($intent=[] OR EXISTS { MATCH (c)-[ir]-(target) WHERE type(ir) IN $intent AND target.user_id=$user AND target.project_id=$project }
              OR EXISTS { MATCH (p)-[ir]->(target) WHERE type(ir) IN $intent AND target.user_id=$user AND target.project_id=$project })
        WITH p,c,d,[t IN $tokens WHERE toLower(c.text) CONTAINS t OR toLower(d.text) CONTAINS t] AS matches
        WHERE size($tokens)=0 OR size(matches)>0
        OPTIONAL MATCH (c)-[r]->(e) WHERE e.user_id=$user AND e.project_id=$project
        WITH p,c,d,matches,collect(DISTINCT CASE WHEN r IS NULL THEN null ELSE {from:c.key,to:e.key,type:type(r)} END) AS direct
        OPTIONAL MATCH (p)-[pr]->(related) WHERE type(pr) IN $reviewed_relationships AND related.user_id=$user AND related.project_id=$project
        WITH c,d,matches,direct,collect(DISTINCT CASE WHEN pr IS NULL THEN null ELSE {from:p.key,to:related.key,type:type(pr)} END) AS related_path
        OPTIONAL MATCH (c)<-[:TESTS_CLAIM]-(experiment:Experiment {user_id:$user,project_id:$project})
        OPTIONAL MATCH (experiment)-[:PRODUCES_RESULT]->(result:Result {user_id:$user,project_id:$project})
        RETURN coalesce(d.source_id,d.key) AS id,d.paper_id AS paper_id,d.page AS page,d.text AS text,d.location AS location,c.key AS claim_key,c.text AS claim_text,direct,
               related_path,collect(DISTINCT CASE WHEN experiment IS NULL THEN null ELSE {id:experiment.key,type:'Experiment',experiment_id:experiment.experiment_id,status:experiment.status} END) AS experiments,
               collect(DISTINCT CASE WHEN result IS NULL THEN null ELSE {id:result.key,type:'Result',run_id:result.run_id,metric:result.metric,value:result.value,status:result.status} END) AS results,
               collect(DISTINCT CASE WHEN experiment IS NULL THEN null ELSE {from:experiment.key,to:c.key,type:'TESTS_CLAIM'} END) AS test_paths,
               collect(DISTINCT CASE WHEN result IS NULL THEN null ELSE {from:experiment.key,to:result.key,type:'PRODUCES_RESULT'} END) AS result_paths,
               size(matches)+CASE WHEN size($intent)>0 THEN 1 ELSE 0 END AS score
        ORDER BY score DESC LIMIT $limit'''
        records=self.read(cypher,user=user_id,project=project_id,papers=paper_ids or [],tokens=tokens,intent=intent,reviewed_relationships=['USES_DATASET','PROPOSES_MODEL','USES_METHOD'],limit=min(top_k,50))
        hits = [{'evidence':Evidence(id=r['id'],paper_id=r['paper_id'],page=r['page'],text=r['text'],location=r['location'],score=float(r['score'])),'entities':[{'id':r['claim_key'],'type':'Claim','text':r['claim_text']}]+[e for e in r.get('experiments',[])+r.get('results',[]) if e], 'path':[p for p in r.get('direct',r.get('path',[]))+r.get('related_path',[])+r.get('test_paths',[])+r.get('result_paths',[]) if p]} for r in records]
        # Reviewed entities may have evidence even when no numeric claim was
        # extracted. Traverse the actual two-edge path rather than requiring
        # every scientific document to contain an accuracy claim.
        if intent != ['TESTS_CLAIM']:
            reviewed = self.read('''MATCH (p:Paper {user_id:$user,project_id:$project})-[r:USES_DATASET|PROPOSES_MODEL|USES_METHOD]->(e)-[m:MENTIONED_IN]->(d:DocumentChunk)
                WHERE e.user_id=$user AND e.project_id=$project
                  AND d.user_id=$user AND d.project_id=$project AND d.paper_id=p.paper_id
                  AND m.review_status='human reviewed'
                  AND ($papers=[] OR p.paper_id IN $papers)
                  AND ($intent=[] OR type(r) IN $relations)
                  AND (size($tokens)=0 OR e.key IN $entity_keys OR any(t IN $tokens WHERE toLower(e.name) CONTAINS t OR toLower(d.text) CONTAINS t))
                RETURN coalesce(d.source_id,d.key) AS id,d.paper_id AS paper_id,d.page AS page,d.text AS text,d.location AS location,
                       e.key AS entity_key,labels(e)[0] AS entity_type,e.name AS name,
                       [{from:p.key,to:e.key,type:type(r)},{from:e.key,to:d.key,type:type(m)}] AS path
                ORDER BY d.key,e.key LIMIT $limit''',user=user_id,project=project_id,papers=paper_ids or [],tokens=tokens,intent=intent,
                entity_keys=[f'{user_id}:{project_id}:{canonical(kind,word)}' for kind in ('Model','Dataset','Metric') for word in words],
                relations={'REFERENCES_DATASET':['USES_DATASET'],'EVALUATES_MODEL':['PROPOSES_MODEL'],'USES_METHOD':['USES_METHOD']}.get(intent[0] if intent else '',[]),limit=min(top_k,50))
            by_id = {hit['evidence'].id:hit for hit in hits}
            for row in reviewed:
                hit=by_id.setdefault(row['id'],{'evidence':Evidence(id=row['id'],paper_id=row['paper_id'],page=row['page'],text=row['text'],location=row['location'],score=1.0),'entities':[],'path':[]})
                entity={'id':row['entity_key'],'type':row['entity_type'],'text':row['name'],'review_status':'human reviewed'}
                if entity not in hit['entities']: hit['entities'].append(entity)
                for edge in row['path']:
                    if edge not in hit['path']: hit['path'].append(edge)
            hits=list(by_id.values())
        return sorted(hits,key=lambda hit:(-hit['evidence'].score,hit['evidence'].id))[:top_k]
