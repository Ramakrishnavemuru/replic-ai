import { test, expect } from '@playwright/test'

test('real API: create account explains invalid input and signs in', async ({ page }) => {
  test.skip(!process.env.RUN_REAL_E2E, 'Requires a running local backend')
  const email = `signup-ui-${Date.now()}@example.com`
  await page.goto('/dashboard')
  await page.getByRole('button', { name: 'Create account' }).click()
  await expect(page.getByRole('alert')).toContainText('Enter a valid email and a password of at least 12 characters')
  await page.getByLabel('Email', { exact: true }).fill(email)
  await page.getByLabel('Password', { exact: true }).fill('safe integration password')
  await page.getByRole('button', { name: 'Create account' }).click()
  await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible()
  await page.reload()
  await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible()
})

test('real Ollama extraction: assistant saves source-linked candidates', async ({ page, request }) => {
  test.skip(!process.env.RUN_AI_E2E, 'Requires a running local backend with Ollama')
  test.setTimeout(90_000)
  const credentials = { email: `extract-ui-${Date.now()}@example.com`, password: 'safe integration password' }
  expect((await request.post('/api/auth/register', { data: credentials })).status()).toBe(201)
  const login = await request.post('/api/auth/login', { data: credentials })
  expect(login.ok()).toBe(true)
  const token = (await login.json()).access_token as string
  const headers = { Authorization: `Bearer ${token}` }
  const projectResponse = await request.post('/api/projects', { headers, data: { name: 'Extraction browser fixture' } })
  expect(projectResponse.status()).toBe(201)
  const project = await projectResponse.json()
  const paperResponse = await request.post(`/api/projects/${project.id}/sample`, { headers })
  expect(paperResponse.status()).toBe(201)
  const paper = await paperResponse.json()
  try {
    await page.addInitScript(value => sessionStorage.setItem('replicai-token', value), token)
    await page.goto('/dashboard#Research%20Assistant')
    await page.getByLabel('Active project').selectOption(String(project.id))
    await page.getByRole('combobox', { name: 'Sources', exact: true }).selectOption(String(paper.id))
    await page.getByRole('button', { name: 'Extract scientific information' }).click()
    await expect(page.getByText('LLM candidate — review required')).toBeVisible({ timeout: 60_000 })
    await expect(page.getByLabel('Structured scientific information')).toContainText('quote')
    const saved = await request.get(`/api/papers/${paper.id}/extractions`, { headers })
    expect(saved.ok()).toBe(true)
    expect((await saved.json()).length).toBe(1)
  } finally {
    await request.delete(`/api/projects/${project.id}`, { headers })
  }
})

test('mocked UI: navigation, search, upload errors, approval, reports, and mobile layout', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  let uploaded = false, approved = false, report = false
  const paper = { id: 1, title: 'Synthetic Iris fixture — a source with a long research paper title', filename: 'sample.pdf', pages: 1, fixture: true }
  const claim = { id: 1, paper_id: 1, paper_title: paper.title, text: 'Iris logistic regression accuracy is 95%.', reported_value: .95, page_number: 1, dataset: 'iris', model: 'logistic_regression', metric: 'accuracy', extraction_method: 'regex candidate; human review required' }
  const experiment = { id: 1, status: 'awaiting_approval', code: 'print("fixture only")', code_sha256: 'fixture-hash', plan: { dataset: 'iris' } }
  await page.addInitScript(() => sessionStorage.setItem('replicai-token', 'test-token'))
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname.replace('/api', '')
    let result: unknown = {}
    let status = 200
    if (path === '/projects') result = [{ id: 1, name: 'Research review' }]
    else if (path === '/dashboard') result = { projects: 1, papers: uploaded ? 1 : 0, claims: uploaded ? 1 : 0, experiments: 0, completed_runs: 0 }
    else if (path.endsWith('/papers') && route.request().method() === 'POST') { uploaded = true; result = { ...paper, graph_status: 'disabled', vector_status: 'not indexed' } }
    else if (path.endsWith('/papers')) result = uploaded ? [paper] : []
    else if (path.endsWith('/activity')) result = { claims: uploaded ? [claim] : [], experiments: [], runs: [], reports: report ? [{ id: 1, experiment_id: 1, run_id: null, created_at: '2026-10-30T00:00:00Z', download_url: '/reports/1/file' }] : [] }
    else if (path === '/papers/1') result = { ...paper, claims: [claim] }
    else if (path.endsWith('/search')) result = { evidence: [] }
    else if (path === '/ai/status') result = { llm: { provider: 'none', configured: false, reason: 'Configure a model' } }
    else if (path.endsWith('/conversations')) result = []
    else if (path.endsWith('/experiments')) { result = experiment; status = 201 }
    else if (path.endsWith('/workflow')) result = { stage: 'coding', next: ['execution'], events: [{ agent: 'coding', detail: 'Prepared baseline' }] }
    else if (path.endsWith('/approve')) { approved = true; result = { approval_id: 1 } }
    else if (path.endsWith('/runs')) { status = 503; result = { detail: 'Podman execution unavailable: test service offline' } }
    else if (path.endsWith('/reports')) { report = true; status = 201; result = { id: 1, download_url: '/reports/1/file' } }
    else if (path === '/reports/1/file') { await route.fulfill({ status: 200, contentType: 'application/pdf', body: '%PDF-1.4 fixture' }); return }
    await route.fulfill({ status, json: result })
  })
  await page.goto('/')
  await page.getByLabel('Active project').selectOption('1')
  await page.getByRole('button', { name: 'Research Papers', exact: false }).click()
  await page.getByLabel('Upload research PDF').setInputFiles({ name: 'invalid.txt', mimeType: 'text/plain', buffer: Buffer.from('bad') })
  await expect(page.getByRole('alert')).toContainText('Choose a nonempty PDF')
  await page.getByLabel('Upload research PDF').setInputFiles({ name: 'fixture.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-test') })
  await expect(page.getByRole('status')).toContainText('Paper saved')
  await expect(page.getByRole('button', { name: /Synthetic Iris fixture/ })).toBeVisible()
  await page.getByLabel('Search papers').fill('missing evidence')
  await page.getByRole('button', { name: 'Search', exact: true }).click()
  await expect(page.getByText('No matching evidence. Try a different phrase.')).toBeVisible()
  await page.getByRole('button', { name: 'Claim Verification', exact: false }).click()
  await page.getByRole('button', { name: 'Plan experiment' }).click()
  await expect(page.getByRole('button', { name: 'Run in Podman' })).toBeDisabled()
  await page.getByRole('button', { name: 'Approve this code' }).click()
  expect(approved).toBe(true)
  await page.getByRole('button', { name: 'Run in Podman' }).click()
  await expect(page.getByRole('alert')).toContainText('Podman execution unavailable')
  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Generate report' }).click()
  expect((await download).suggestedFilename()).toBe('verification-1.pdf')
  await page.getByRole('button', { name: 'Agent Workflow', exact: false }).click()
  await expect(page.getByText('Prepared baseline')).toBeVisible()
  await page.getByRole('button', { name: 'Research Reports', exact: false }).click()
  await expect(page.getByRole('button', { name: 'Download report #1' })).toBeVisible()
  await page.getByRole('button', { name: 'Switch to dark theme' }).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  }
  expect(errors).toEqual([])
})

test('real API: register, project, PDF upload, claims, planning, report, persistence and cleanup', async ({ page, request },testInfo) => {
  const screenshots=process.env.LAB_ISOLATED?testInfo.outputPath('screens'):'../docs/ui-screenshots'
  test.skip(!process.env.RUN_REAL_E2E, 'Opt in with RUN_REAL_E2E=1 against a running local backend')
  test.setTimeout(120_000)
  const credentials = { email: `ui-${Date.now()}@example.com`, password: 'safe integration password' }
  const register = await request.post('/api/auth/register', { data: credentials })
  expect(register.status()).toBe(201)
  await page.goto('/')
  await page.getByLabel('Email', { exact: true }).fill(credentials.email)
  await page.getByLabel('Password', { exact: true }).fill(credentials.password)
  await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  await page.getByLabel('New project', { exact: true }).fill('Browser acceptance fixture')
  await page.getByRole('button', { name: 'Create project' }).click()
  await expect(page.getByLabel('Active project')).not.toHaveValue('')
  await page.getByRole('button', { name: 'Research Papers', exact: false }).click()
  await page.getByLabel('Upload research PDF').setInputFiles('../sample-data/synthetic_iris_claim.pdf')
  await expect(page.getByRole('button', { name: /Synthetic Iris/ }).first()).toBeVisible({timeout:60_000})
  await page.getByRole('button', { name: 'Claim Verification', exact: false }).click()
  await page.getByRole('button', { name: 'Plan experiment' }).click()
  await expect(page.getByRole('button', { name: 'Run in Podman' })).toBeDisabled()
  await page.getByRole('button', { name: 'Approve this code' }).click()
  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Generate report' }).click()
  expect((await download).suggestedFilename()).toMatch(/^verification-\d+\.pdf$/)
  await page.reload()
  await page.getByLabel('Active project').selectOption({ label: 'Browser acceptance fixture' })
  await expect(page.getByRole('button', { name: /Open experiment #/ })).toHaveCount(1)
  await page.getByRole('button', { name: /Open experiment #/ }).click()
  await expect(page.getByRole('button', { name: 'Run in Podman' })).toBeEnabled()
  const runtimeErrors:string[]=[]
  page.on('pageerror',error=>runtimeErrors.push(error.message))
  for(const title of ['Dashboard','Research Papers','Claim Verification','Experiments','Agent Workflow','Research Reports','Research Assistant','Knowledge Graph','Settings']){
    await page.getByRole('button',{name:title,exact:false}).first().click()
    await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible()
    await page.setViewportSize({width:1440,height:1000})
    await page.evaluate(()=>scrollTo(0,0))
    await page.screenshot({path:`${screenshots}/${title.toLowerCase().replaceAll(' ','-')}-desktop.png`,fullPage:true})
    await page.setViewportSize({width:390,height:844})
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
    if(['Dashboard','Experiments'].includes(title))await page.screenshot({path:`${screenshots}/${title.toLowerCase()}-mobile.png`,fullPage:true})
  }
  await page.getByRole('button',{name:'Check services'}).click()
  await expect(page.getByRole('status')).toHaveCount(0)
  await page.getByRole('button',{name:'Switch to dark theme'}).click()
  await page.getByRole('button',{name:'Dashboard',exact:false}).click()
  await page.setViewportSize({width:1440,height:1000})
  await page.screenshot({path:screenshots+'/dashboard-dark.png',fullPage:true})
  expect(runtimeErrors).toEqual([])
  await page.getByRole('button', { name: 'Research Papers', exact: false }).click()
  page.once('dialog', dialog => dialog.accept())
  await page.getByRole('button', { name: 'Delete project' }).click()
  await expect(page.getByLabel('Active project')).toHaveValue('')
})

test('mocked assistant: pending state, citations, conversation, extraction review, evaluation, and errors', async ({page}) => {
  let selectedConversation = false
  await page.addInitScript(() => sessionStorage.setItem('replicai-token','test-token'))
  await page.route('**/api/**', async route => {
    const path=new URL(route.request().url()).pathname.replace('/api','')
    const entry={question:'What is reported?',response:{conversation_id:1,answer:{statements:[{text:'The fixture reports 95%.',citations:['e1'],kind:'reported'}],insufficient_evidence:false,missing_information:''},evidence:[{id:'e1',paper_id:1,page:1,text:'Fixture reports 95%.',score:1,title:'Iris fixture'}],attempts:[],retrieval_latency_ms:3,answer_latency_ms:4}}
    let result:unknown={}
    if(path==='/projects')result=[{id:1,name:'Review'}]
    else if(path==='/dashboard')result={projects:1,papers:1,claims:1,experiments:0,completed_runs:0}
    else if(path.endsWith('/papers'))result=[{id:1,title:'Iris fixture',pages:1,fixture:true}]
    else if(path.endsWith('/activity'))result={claims:[],experiments:[],runs:[],reports:[]}
    else if(path==='/ai/status')result={llm:{provider:'fixture',model:'mocked',configured:true,reachable:true},reranking_enabled:true}
    else if(path.endsWith('/conversations'))result=[{id:1,title:'Saved question'}]
    else if(path==='/conversations/1'){selectedConversation=true;result=[entry]}
    else if(path.endsWith('/chat')){await new Promise(resolve=>setTimeout(resolve,300));result=entry.response}
    else if(path.endsWith('/index'))result={chunks:1}
    else if(path.endsWith('/extract'))result={id:1,extraction:{items:[]},reviewed:false}
    else if(path==='/extractions/1')result={id:1,reviewed:true,graph_status:'unavailable; retry graph-index'}
    else if(path.endsWith('/extractions'))result=[{id:1,extraction:{items:[]},reviewed:true}]
    else if(path.endsWith('/evaluations')){const record={dataset:'Synthetic fixture',results:[{mode:'hybrid',means:{recall_at_k:1,precision_at_k:1,mrr:1},measured_cases:1}]};result=route.request().method()==='GET'?[record]:record}
    else if(path==='/papers/1/file'){await route.fulfill({status:200,contentType:'application/pdf',body:'%PDF-1.4 fixture'});return}
    await route.fulfill({json:result})
  })
  await page.goto('/')
  await page.getByLabel('Active project').selectOption('1')
  await page.getByRole('button',{name:'Research Assistant',exact:false}).click()
  await page.getByRole('combobox',{name:'Sources',exact:true}).selectOption('1')
  await page.getByRole('button',{name:'Index selected papers'}).click()
  await expect(page.getByRole('status')).toContainText('Semantic index saved')
  await page.getByRole('button',{name:'Extract scientific information'}).click()
  await expect(page.getByLabel('Structured scientific information')).toBeVisible()
  await page.getByRole('button',{name:'Save review'}).click()
  await expect(page.getByRole('status')).toContainText('Graph: unavailable')
  await page.getByLabel('Question',{exact:true}).fill('What is reported?')
  await page.getByRole('button',{name:'Ask with evidence'}).click()
  await expect(page.getByRole('button',{name:'Working…'})).toBeDisabled()
  await expect(page.getByText('The fixture reports 95%.')).toBeVisible()
  await page.getByRole('button',{name:'Paper 1 · p. 1'}).click()
  await expect(page.getByTitle('Cited PDF page')).toBeVisible()
  await page.getByRole('button',{name:'Close source preview'}).click()
  await page.getByRole('combobox',{name:'Conversation',exact:true}).selectOption('')
  await page.getByRole('combobox',{name:'Conversation',exact:true}).selectOption('1')
  expect(selectedConversation).toBe(true)
  await page.getByText('Retrieval evaluation',{exact:true}).click()
  await page.getByRole('button',{name:'Run comparison'}).click()
  await expect(page.getByRole('cell',{name:'hybrid',exact:true})).toBeVisible()
  await page.getByRole('button',{name:'Load last evaluation'}).click()
  await page.getByRole('button',{name:'Review saved extraction'}).click()
  await page.getByLabel('Structured scientific information').fill('invalid json')
  await page.getByRole('button',{name:'Save review'}).click()
  await expect(page.getByRole('alert')).toBeVisible()
})

test('mocked graph: filters, keyboard node inspection, zoom, source links, refresh and errors',async({page})=>{
  await page.addInitScript(()=>sessionStorage.setItem('replicai-token','test-token'))
  let fail=false
  await page.route('**/api/**',async route=>{
    const path=new URL(route.request().url()).pathname.replace('/api','')
    let result:unknown={}
    if(path==='/projects')result=[{id:1,name:'Graph review'}]
    else if(path==='/dashboard')result={projects:1,papers:1,claims:1,experiments:0,completed_runs:0}
    else if(path.endsWith('/papers'))result=[{id:1,title:'Fixture',pages:1,fixture:true}]
    else if(path.endsWith('/activity'))result={claims:[],experiments:[],runs:[],reports:[]}
    else if(path.endsWith('/conversations'))result=[]
    else if(path==='/ai/status')result={llm:{provider:'none',configured:false}}
    else if(path.endsWith('/knowledge-graph')){
      if(fail){await route.fulfill({status:503,json:{detail:'Neo4j unavailable'}});return}
      result={nodes:[{id:'p1',type:'Paper',label:'Fixture',properties:{paper_id:1}},{id:'c1',type:'Claim',label:'Accuracy claim',properties:{paper_id:1,page:1}}],edges:[{from:'p1',to:'c1',type:'HAS_CLAIM'}]}
    }
    else if(path.endsWith('/graph-index'))result={claims:1}
    else if(path.endsWith('/pages/1'))result={text:'Source fixture claim'}
    else if(path.endsWith('/file')){await route.fulfill({status:200,contentType:'application/pdf',body:'%PDF-1.4 fixture'});return}
    await route.fulfill({json:result})
  })
  await page.goto('/')
  await page.getByLabel('Active project').selectOption('1')
  await page.getByRole('button',{name:'Knowledge Graph',exact:false}).click()
  await page.getByLabel('Inspect entity (keyboard accessible)').selectOption('c1')
  await expect(page.getByRole('heading',{name:'Claim: Accuracy claim'})).toBeVisible()
  for(const name of ['Fit','Zoom in','Zoom out','Focus connected nodes'])await page.getByRole('button',{name,exact:true}).click()
  await page.getByRole('button',{name:'View source page'}).click()
  await expect(page.getByText('Source fixture claim')).toBeVisible()
  await page.getByRole('button',{name:'Close source',exact:true}).click()
  await page.getByLabel('Find entity').fill('no match')
  await expect(page.getByText('No entities match these filters.')).toBeVisible()
  await expect(page.getByRole('button',{name:'Fit',exact:true})).toBeDisabled()
  await page.getByLabel('Find entity').clear()
  await page.getByRole('combobox',{name:'Entity type',exact:true}).selectOption('Claim')
  await expect(page.getByLabel('Inspect entity (keyboard accessible)').locator('option')).toHaveCount(2)
  await page.getByRole('button',{name:'Index project papers'}).click()
  fail=true
  await page.getByRole('button',{name:'Refresh graph'}).click()
  await expect(page.getByRole('alert')).toContainText('Neo4j unavailable')
})

test('real AI services: uploaded paper to GraphRAG answer, source citation, and graph inspection',async({page,request},testInfo)=>{
  test.skip(!process.env.RUN_AI_E2E,'Requires backend configured with working Neo4j and local LLM')
  test.setTimeout(120_000)
  const credentials={email:`ai-ui-${Date.now()}@example.com`,password:'safe integration password'}
  expect((await request.post('/api/auth/register',{data:credentials})).status()).toBe(201)
  await page.goto('/')
  await page.getByLabel('Email',{exact:true}).fill(credentials.email)
  await page.getByLabel('Password',{exact:true}).fill(credentials.password)
  await page.getByRole('button',{name:'Sign in',exact:true}).click()
  await page.getByLabel('New project',{exact:true}).fill('Live AI browser fixture')
  await page.getByRole('button',{name:'Create project'}).click()
  await page.getByRole('button',{name:'Research Papers',exact:false}).click()
  await page.getByLabel('Upload research PDF').setInputFiles('../sample-data/synthetic_iris_claim.pdf')
  await expect(page.getByRole('status')).toContainText('Graph: indexed',{timeout:60_000})
  await page.getByRole('button',{name:'Knowledge Graph',exact:false}).click()
  await page.getByText('Legacy Neo4j explorer', { exact: true }).click()
  const entity=page.getByRole('combobox',{name:'Inspect entity (keyboard accessible)'})
  await expect.poll(()=>entity.locator('option').count()).toBeGreaterThan(1)
  await expect(page.getByRole('img',{name:'Interactive project knowledge graph'})).toBeVisible()
  await page.screenshot({path:testInfo.outputPath('live-knowledge-graph.png'),fullPage:true})
  await page.getByRole('button',{name:'Research Assistant',exact:false}).click()
  await page.getByText('Legacy assistant, extraction and evaluation tools', { exact: true }).click()
  await page.getByRole('combobox',{name:'Retrieval',exact:true}).selectOption('graphrag')
  await page.getByLabel('Question',{exact:true}).fill('What accuracy is reported for Iris?')
  await page.getByRole('button',{name:'Ask with evidence'}).click()
  await expect(page.getByRole('button',{name:/Paper \d+ · p\. 1/}).first()).toBeVisible({timeout:90_000})
  await page.evaluate(()=>scrollTo(0,0))
  await page.screenshot({path:testInfo.outputPath('live-research-answer.png'),fullPage:true})
  await page.getByRole('button',{name:/Paper \d+ · p\. 1/}).first().click()
  await expect(page.getByTitle('Cited PDF page')).toBeVisible()
  await page.getByRole('button',{name:'Research Papers',exact:false}).click()
  page.once('dialog',dialog=>dialog.accept())
  await page.getByRole('button',{name:'Delete project'}).click()
  await expect(page.getByLabel('Active project')).toHaveValue('')
})
