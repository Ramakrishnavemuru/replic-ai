import { useEffect, useRef, useState } from 'react'
import type { createApi } from './api'

type Evidence = {id:string; paper_id:number; page:number; text:string; score:number; title:string; relationship_path?: Array<{from:string;to:string;type:string}>}
type Response = {conversation_id:number; answer:{statements:Array<{text:string; citations:string[]; kind:string}>; insufficient_evidence:boolean; missing_information:string}; evidence:Evidence[]; attempts:unknown[]; retrieval_latency_ms:number; answer_latency_ms:number}
type Entry = {question:string; response:Response}
type Props = {projectId:number; token:string; papers:Array<{id:number;title:string}>; api:ReturnType<typeof createApi>}
type ServiceStatus = {llm:{provider:string;model:string;reason:string|null;reachable:boolean|null;configured:boolean};reranking_enabled:boolean}
type Evaluation = {dataset:string;results:Array<{mode:string;means:{recall_at_k:number|null;precision_at_k:number|null;mrr:number|null};measured_cases:number}>}

export function ResearchAssistant({projectId,token,papers,api}:Props) {
  const [question,setQuestion] = useState('')
  const [mode,setMode] = useState('hybrid')
  const [paperId,setPaperId] = useState('')
  const [rerank,setRerank] = useState(false)
  const [corrective,setCorrective] = useState(true)
  const [status,setStatus] = useState<ServiceStatus|null>(null)
  const [history,setHistory] = useState<Array<{id:number;title:string}>>([])
  const [conversation,setConversation] = useState<number|null>(null)
  const [entries,setEntries] = useState<Entry[]>([])
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  const [notice,setNotice] = useState('')
  const [preview,setPreview] = useState('')
  const [evaluation,setEvaluation] = useState<Evaluation|null>(null)
  const [extraction,setExtraction] = useState<{id:number; text:string; reviewed:boolean}|null>(null)
  useEffect(() => {
    let active = true
    api('/ai/status?probe=true').then(value=>{if(active)setStatus(value)}).catch(e=>{if(active)setError(String(e))})
    api(`/projects/${projectId}/conversations`).then(value=>{if(active)setHistory(value)}).catch(e=>{if(active)setError(String(e))})
    return ()=>{active=false}
  },[projectId,api])
  useEffect(()=>()=>{if(preview)URL.revokeObjectURL(preview.split('#')[0])},[preview])
  const pending=useRef(false)
  async function action(work:()=>Promise<void>) {
    if(pending.current)return
    pending.current=true
    setBusy(true);setError('');setNotice('')
    try{await work()}catch(e){setError(e instanceof Error?e.message:String(e))}finally{pending.current=false;setBusy(false)}
  }
  async function cite(hit:Evidence) {
    await action(async()=>{
      const response = await fetch(`/api/papers/${hit.paper_id}/file`,{headers:token==='cookie'?{}:{Authorization:`Bearer ${token}`}})
      if(!response.ok)throw new Error('Source document is no longer available')
      setPreview(URL.createObjectURL(await response.blob())+`#page=${hit.page}`)
    })
  }
  return <section className="card assistant"><p className="eyebrow">EVIDENCE-GROUNDED RESEARCH</p><h2>Research assistant</h2>
    <p className="muted">{status?`${status.llm.provider} · ${status.llm.model||'no model configured'} · ${status.llm.reason||(status.llm.reachable?'connected':'connection unverified')}`:'Checking model configuration…'}</p>
    <div className="row"><label>Sources<select disabled={busy} value={paperId} onChange={e=>{setPaperId(e.target.value);setExtraction(null)}}><option value="">All project papers</option>{papers.map(p=><option key={p.id} value={p.id}>{p.title}</option>)}</select></label>
    <label>Retrieval<select disabled={busy} value={mode} onChange={e=>setMode(e.target.value)}><option value="bm25">BM25 keyword</option><option value="vector">Semantic vector</option><option value="hybrid">Hybrid RRF</option><option value="graphrag">GraphRAG</option></select></label>
    <label><input type="checkbox" disabled={busy||!status?.reranking_enabled} checked={rerank} onChange={e=>setRerank(e.target.checked)}/> Cross-encoder reranking</label><label><input disabled={busy} type="checkbox" checked={corrective} onChange={e=>setCorrective(e.target.checked)}/> Corrective retrieval</label></div>
    <div className="row"><button disabled={busy||!papers.length} className="secondary" onClick={()=>action(async()=>{for(const p of papers.filter(p=>!paperId||p.id===Number(paperId))){await api(`/papers/${p.id}/index`,{method:'POST'})}setNotice('Semantic index saved.')} )}>Index selected papers</button>
    <button disabled={busy||!paperId||!status?.llm.configured||status.llm.reachable===false} className="secondary" onClick={()=>action(async()=>{const result=await api(`/papers/${paperId}/extract`,{method:'POST',signal:AbortSignal.timeout(600_000)});setExtraction({id:result.id,text:JSON.stringify(result.extraction,null,2),reviewed:result.reviewed})})}>Extract scientific information</button>
    <button disabled={busy||!paperId} className="secondary" onClick={()=>action(async()=>{const records=await api(`/papers/${paperId}/extractions`);if(!records.length){setNotice('No saved extraction for this paper.');return}const r=records[0];setExtraction({id:r.id,text:JSON.stringify(r.extraction,null,2),reviewed:r.reviewed})})}>Review saved extraction</button></div>
    {extraction&&<div><p>{extraction.reviewed?'Human reviewed':'LLM candidate — review required'}. Quotes must match the cited page exactly. Existing regex claims are preserved.</p><label>Structured scientific information<textarea disabled={busy} rows={12} value={extraction.text} onChange={e=>setExtraction({...extraction,text:e.target.value})}/></label><button disabled={busy} onClick={()=>action(async()=>{const saved=await api(`/extractions/${extraction.id}`,{method:'PUT',body:JSON.stringify({extraction:JSON.parse(extraction.text)})});setExtraction({...extraction,reviewed:true});setNotice(`Reviewed extraction saved. Graph: ${saved.graph_status}.`)})}>Save review</button></div>}
    <label>Conversation<select disabled={busy} value={conversation||''} onChange={e=>action(async()=>{const id=Number(e.target.value);const saved=id?await api(`/conversations/${id}`):[];setEntries(saved);setConversation(id||null)})}><option value="">New conversation</option>{history.map(h=><option key={h.id} value={h.id}>{h.title}</option>)}</select></label>
    <div aria-live="polite">{entries.map((entry,index)=><article className="chatEntry" key={index}><h3>{entry.question}</h3>{entry.response.answer.insufficient_evidence&&<p>Insufficient evidence: {entry.response.answer.missing_information}</p>}{entry.response.answer.statements.map((statement,i)=><p key={i}><small>{statement.kind}</small><br/>{statement.text}{statement.citations.map(id=>{const hit=entry.response.evidence.find(e=>e.id===id);return hit?<button key={id} className="citation" onClick={()=>cite(hit)}>Paper {hit.paper_id} · p. {hit.page}</button>:null})}</p>)}<details><summary>Retrieval evidence and correction trace ({entry.response.retrieval_latency_ms.toFixed(0)} ms)</summary>{entry.response.evidence.map(hit=><blockquote key={hit.id}><p>{hit.text}</p><button className="citation" onClick={()=>cite(hit)}>{hit.title} · page {hit.page}</button><small> Score: {hit.score.toFixed(4)}</small>{hit.relationship_path?.map((path,j:number)=><small key={j}> Graph path: {path.from} → {path.to} ({path.type})</small>)}</blockquote>)}<pre>{JSON.stringify(entry.response.attempts,null,2)}</pre><small>Answer latency {entry.response.answer_latency_ms.toFixed(0)} ms</small></details></article>)}</div>
    <form onSubmit={e=>{e.preventDefault();action(async()=>{const response=await api(`/projects/${projectId}/chat`,{method:'POST',body:JSON.stringify({query:question,mode,paper_ids:paperId?[Number(paperId)]:[],rerank,corrective,conversation_id:conversation})});setEntries([...entries,{question,response}]);setConversation(response.conversation_id);setQuestion('');setHistory(await api(`/projects/${projectId}/conversations`))})}}><label>Question<textarea maxLength={2000} disabled={busy} rows={2} value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Which dataset and metrics does this paper report?"/></label><button disabled={busy||!papers.length||question.trim().length<2||!status?.llm.configured||status.llm.reachable===false}>{busy?'Working…':'Ask with evidence'}</button></form>
    {!status?.llm.configured&&<p className="muted">Answers and new scientific extraction require a configured backend LLM. Keyword evidence search remains available in Research Papers.</p>}
    {busy&&<p role="status">Processing research request…</p>}
    {error&&<p role="alert" className="error">{error}</p>}{notice&&<p role="status">{notice}</p>}
    {preview&&<div><button className="secondary" onClick={()=>setPreview('')}>Close source preview</button><iframe title="Cited PDF page" src={preview} width="100%" height="520"/></div>}
    <details><summary>Retrieval evaluation</summary><p>Measured comparison on the synthetic Iris sample. Add and index the sample first. Model-dependent modes show blockers if unavailable.</p><button disabled={busy} onClick={()=>action(async()=>setEvaluation(await api(`/projects/${projectId}/evaluations`,{method:'POST'})))}>Run comparison</button><button className="secondary" disabled={busy} onClick={()=>action(async()=>{const records=await api(`/projects/${projectId}/evaluations`);setEvaluation(records[0]||null);if(!records.length)setNotice('No saved evaluation')})}>Load last evaluation</button>{evaluation&&<><p>{evaluation.dataset}</p><table><thead><tr><th>Mode</th><th>Recall</th><th>Precision</th><th>MRR</th><th>Cases measured</th></tr></thead><tbody>{evaluation.results.map((r)=><tr key={r.mode}><td>{r.mode}</td><td>{r.means.recall_at_k?.toFixed(3)??'Blocked'}</td><td>{r.means.precision_at_k?.toFixed(3)??'—'}</td><td>{r.means.mrr?.toFixed(3)??'—'}</td><td>{r.measured_cases}</td></tr>)}</tbody></table><pre>{JSON.stringify(evaluation,null,2)}</pre></>}</details>
  </section>
}
