import {useCallback,useEffect,useRef,useState} from 'react'
import cytoscape from 'cytoscape'
import type {createApi} from './api'
type Props={projectId:number;token:string;api:ReturnType<typeof createApi>}
type Node={id:string;type:string;label:string;properties:Record<string,unknown>}
type Edge={from:string;to:string;type:string}
export function KnowledgeGraph({projectId,token,api}:Props){
 const mount=useRef<HTMLDivElement>(null)
 const cy=useRef<cytoscape.Core|null>(null)
 const [nodes,setNodes]=useState<Node[]>([]),[edges,setEdges]=useState<Edge[]>([])
 const [selected,setSelected]=useState<Node|null>(null),[filter,setFilter]=useState(''),[search,setSearch]=useState(''),[error,setError]=useState('')
 const [busy,setBusy]=useState(false),[loaded,setLoaded]=useState(false)
 const [sourceUrl,setSourceUrl]=useState(''),[sourcePage,setSourcePage]=useState(1),[sourceText,setSourceText]=useState('')
 useEffect(()=>()=>{if(sourceUrl)URL.revokeObjectURL(sourceUrl)},[sourceUrl])
 const load=useCallback(async(signal?:AbortSignal)=>{
  setBusy(true);setError('')
  try{const result=await api(`/projects/${projectId}/knowledge-graph?limit=300`,{signal});if(!signal?.aborted){setNodes(result.nodes);setEdges(result.edges);setSelected(null);setLoaded(true)}}
  catch(e){if(!signal?.aborted)setError(e instanceof Error?e.message:String(e))}
  finally{if(!signal?.aborted)setBusy(false)}
 },[projectId,api])
 useEffect(()=>{const controller=new AbortController();load(controller.signal);return()=>controller.abort()},[load])
 useEffect(()=>{
  if(!mount.current)return
  const shown=nodes.filter(n=>(!filter||n.type===filter)&&(!search||n.label.toLowerCase().includes(search.toLowerCase())))
  const ids=new Set(shown.map(n=>n.id))
  cy.current=cytoscape({container:mount.current,elements:[...shown.map(n=>({data:{id:n.id,label:n.label.slice(0,48),type:n.type}})),...edges.filter(e=>ids.has(e.from)&&ids.has(e.to)).map((e,i)=>({data:{id:`edge-${i}`,source:e.from,target:e.to,label:e.type}}))],style:[{selector:'node',style:{label:'data(label)','background-color':'#4a7790','text-wrap':'wrap','text-max-width':'120px','font-size':'10px',color:'#173245','text-valign':'bottom','text-margin-y':8,width:28,height:28}},{selector:'node[type="Claim"]',style:{'background-color':'#c07a39'}},{selector:'node[type="Paper"]',style:{'background-color':'#285b80'}},{selector:'node[type="Dataset"]',style:{'background-color':'#548c69'}},{selector:'edge',style:{width:1,'line-color':'#b4cbd6','target-arrow-shape':'triangle','target-arrow-color':'#b4cbd6','curve-style':'bezier',label:'data(label)','font-size':'8px',color:'#576d78'}}],layout:{name:'cose',animate:false},minZoom:.2,maxZoom:3})
  cy.current.on('tap','node',event=>setSelected(nodes.find(n=>n.id===event.target.id())||null))
  const observer=new ResizeObserver(()=>{cy.current?.resize()});observer.observe(mount.current)
  return ()=>{observer.disconnect();cy.current?.destroy();cy.current=null}
 },[nodes,edges,filter,search])
 async function openSource(node:Node){
  const paperId=Number(node.properties.paper_id),page=Number(node.properties.page)
  if(!Number.isInteger(paperId)||!Number.isInteger(page)){setError('This node has no linked source page');return}
  setBusy(true);setError('')
  try{
   const source=await api(`/papers/${paperId}/pages/${page}`)
   const r=await fetch('/api/papers/'+paperId+'/file',{headers:token==='cookie'?{}:{Authorization:'Bearer '+token},signal:AbortSignal.timeout(60_000)})
   if(!r.ok)throw new Error('Source PDF unavailable')
   setSourceText(source.text);setSourcePage(page);setSourceUrl(URL.createObjectURL(await r.blob()))
  }catch(e){setError(e instanceof Error?e.message:String(e))}finally{setBusy(false)}
 }
 function focusNeighbors(){
  if(!selected||!cy.current)return
  const center=cy.current.getElementById(selected.id)
  if(!center.empty())cy.current.fit(center.closedNeighborhood(),80)
 }
 const types=[...new Set(nodes.map(n=>n.type))]
 const shown=nodes.filter(n=>(!filter||n.type===filter)&&(!search||n.label.toLowerCase().includes(search.toLowerCase())))
 async function indexPapers(){
  setBusy(true);setError('')
  try{
   const papers:Array<{id:number}>=await api(`/projects/${projectId}/papers`)
   if(!papers.length)throw new Error('Upload a paper before indexing')
   for(const paper of papers)await api(`/papers/${paper.id}/graph-index`,{method:'POST'})
   await load()
  }catch(e){setError(e instanceof Error?e.message:String(e))}finally{setBusy(false)}
 }
 return <section className="card"><div className="sectionHead"><div><p className="eyebrow">NEO4J KNOWLEDGE GRAPH</p><h2>Graph explorer</h2></div><button disabled={busy} className="secondary" onClick={()=>load()}>Refresh graph</button></div>
  {busy&&<p role="status">Loading graph evidence…</p>}{error&&<p role="alert" className="error">{error}. Check backend graph settings and retry Refresh graph.</p>}
  <p className="muted">Graph indexing is separate from the semantic vector index. Retry indexing after restoring Neo4j.</p><button className="secondary" disabled={busy} onClick={indexPapers}>Index project papers</button>
  <div className="row"><label>Entity type<select value={filter} onChange={e=>{setFilter(e.target.value);setSelected(null)}}><option value="">All types</option>{types.map(t=><option key={t}>{t}</option>)}</select></label><label>Find entity<input value={search} onChange={e=>{setSearch(e.target.value);setSelected(null)}} placeholder="Search graph labels"/></label><button disabled={!shown.length||busy} className="secondary" onClick={()=>cy.current?.fit()}>Fit</button><button disabled={!shown.length||busy} className="secondary" onClick={()=>{if(cy.current)cy.current.zoom(Math.min(3,cy.current.zoom()*1.25))}}>Zoom in</button><button disabled={!shown.length||busy} className="secondary" onClick={()=>{if(cy.current)cy.current.zoom(Math.max(.2,cy.current.zoom()*.8))}}>Zoom out</button></div>
  {!busy&&loaded&&!shown.length&&<p className="muted">{nodes.length?'No entities match these filters.':'No graph entities indexed. Configure Neo4j and index the source papers.'}</p>}
  <div ref={mount} className="knowledgeGraph" role="img" aria-label="Interactive project knowledge graph"/>
  <label>Inspect entity (keyboard accessible)<select value={selected?.id||''} onChange={e=>setSelected(nodes.find(n=>n.id===e.target.value)||null)}><option value="">Select an entity</option>{shown.map(n=><option key={n.id} value={n.id}>{n.type}: {n.label}</option>)}</select></label>
  {selected&&<article><h3>{selected.type}: {selected.label}</h3><pre>{JSON.stringify(selected.properties,null,2)}</pre>{edges.filter(e=>e.from===selected.id||e.to===selected.id).map((e,i)=><p key={i}><small>{e.from} → {e.to} ({e.type})</small></p>)}<div className="row"><button disabled={busy} className="secondary" onClick={focusNeighbors}>Focus connected nodes</button>{(selected.type==='Claim'||selected.type==='DocumentChunk')&&<button disabled={busy} onClick={()=>openSource(selected)}>View source page</button>}</div></article>}
  {sourceText&&<article><div className="sectionHead"><h3>Source PDF · page {sourcePage}</h3><button className="secondary" onClick={()=>{setSourceUrl('');setSourceText('')}}>Close source</button></div><pre>{sourceText}</pre>{sourceUrl&&<a href={`${sourceUrl}#page=${sourcePage}`} target="_blank" rel="noopener noreferrer">Open original PDF</a>}</article>}
  <small>{shown.length} of {nodes.length} loaded nodes, {edges.length} loaded relationships. At most 300 nodes are requested from the authenticated Neo4j API; larger graphs may be truncated.</small>
 </section>
}
