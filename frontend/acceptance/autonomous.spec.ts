import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
test('autonomous studio and reviewer checkpoints', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  await page.goto('/')
  await button('Create account').click()
  await page.getByLabel('Email', { exact: true }).fill('lab' + Date.now() + '@example.org')
  await page.getByLabel('Password', { exact: true }).fill('synthetic study fixture')
  await button('Create account').click()
  await button('New workspace').click()
  await page.getByLabel('Workspace name').fill('Replication review')
  await button('Create workspace').click()
  await button('Research Workspaces').click()
  await button('Open workspace').click()
  await page.getByLabel('Choose PDF files').setInputFiles({
    name: 'study.pdf',
    mimeType: 'application/pdf',
    buffer: execFileSync(
      process.env.REPLICAI_TEST_PYTHON || '.venv/bin/python',
      ['-c', 'import sys;from backend.tests.phase_fixture import pdf;sys.stdout.buffer.write(pdf())'],
      { cwd: '..' },
    ),
  })
  await expect(page.locator('.paperRow .completed')).toHaveCount(1, { timeout: 30000 })
  await button('Dataset Library').click()
  await page.getByLabel('Source paper').selectOption({ index: 1 })
  await page.getByLabel('Testable claim').selectOption({ index: 1 })
  await page.getByLabel('Dataset name').fill('Example Set')
  await page.getByLabel('Target column').fill('label')
  await page.getByLabel('Choose tabular file').setInputFiles({
    name: 'sample.csv',
    mimeType: 'text/csv',
    buffer: Buffer.from(
      'x,label\n' + Array.from({ length: 40 }, (_, i) => i + ',' + Number(i >= 20)).join('\n'),
    ),
  })
  await button('Upload and analyze').click()
  await expect(page.getByText('Quality overview')).toBeVisible()
  await expect(page.getByLabel('Histogram')).toBeVisible()
  test.setTimeout(110000)
  const first = 'Compare the reported synthetic accuracy and methods'
  const second = 'Review a second independent request for the same claim'
  const start = async (objective: string, another = false) => {
    await button('Autonomous Research').click()
    if (another) await button('New workflow').click()
    await page.getByLabel('Research objective').fill(objective)
    await page.getByLabel('Workflow type').selectOption('reproduction')
    await page.locator('.sourceChoices input').first().check()
    await page.getByRole('combobox', { name: 'Scientific claim', exact: true }).selectOption({ index: 1 })
    await page.getByRole('combobox', { name: 'Dataset', exact: true }).selectOption({ index: 1 })
    await expect(page.getByLabel('Frozen version')).toContainText('40 rows')
    await button('Create research plan').click()
    await expect(page.getByText('Supervisor plan')).toBeVisible()
    await button('Start workflow').click()
    await expect(button('Review request')).toBeVisible({ timeout: 30000 })
  }
  await start(first)
  await expect(page.getByText('Activity timeline')).toBeVisible()
  await expect(page.locator('.eventLog')).toContainText('tool completed')
  await expect(page.locator('.agentNode')).toHaveCount(10)
  await page.locator('.dispatch').scrollIntoViewIfNeeded()
  await page.screenshot({ path: info.outputPath('agents.png') })
  await page.getByLabel('Filter by event status').selectOption('tool_completed')
  await expect(page.locator('.eventLog')).not.toContainText('tool requested')
  await button('Review request').click()
  await expect(button('Approve frozen request')).toBeDisabled()
  await page.screenshot({ path: info.outputPath('approval.png') })
  // Two independent requests must never share reviewer input or confirmation.
  await start(second, true)
  await button('Review request').click()
  const queue = page.locator('.queue .activityLink')
  const count = button('Approval Center').locator('b')
  await expect(queue).toHaveCount(2)
  await expect(count).toHaveText('2')
  const heading = (name: string) => page.getByRole('heading', { name, exact: true })
  const review = page.getByLabel(/I reviewed all/)
  await expect(heading(second)).toBeVisible()
  await page.getByLabel('Reviewer note').fill('Second request only')
  await review.check()
  await queue.filter({ hasText: first }).click()
  await expect(heading(first)).toBeVisible()
  await expect(review).not.toBeChecked()
  await expect(page.getByLabel('Reviewer note')).toHaveValue('')
  await expect(button('Approve frozen request')).toBeDisabled()
  await page.screenshot({ path: info.outputPath('queue.png') })
  await queue.filter({ hasText: second }).click()
  await expect(heading(second)).toBeVisible()
  await expect(review).not.toBeChecked()
  await button('Reject').click()
  await expect(queue).toHaveCount(1)
  await expect(count).toHaveText('1')
  await queue.filter({ hasText: first }).click()
  await expect(heading(first)).toBeVisible()
  await expect(button('Approve frozen request')).toBeDisabled()
  await page.getByText('Python source').click()
  await expect(page.getByText(/Reviewed configuration SHA-256/)).toBeVisible()
  if (process.env.RUN_LAB_INTEGRATION === '1') {
    await page.getByLabel(/I reviewed all/).check()
    await button('Approve frozen request').click()
    await expect(button('Open research report')).toBeVisible({ timeout: 35000 })
    await button('Open research report').click()
    await expect(page.getByText('Reproduction measurements')).toBeVisible()
    await expect(page.locator('.auto')).toContainText('inconclusive')
    await expect(page.getByText('Published evidence')).toBeVisible()
  }
  if (process.env.RUN_LAB_INTEGRATION === '1') {
    await button('Research Reports').click()
    await page.getByLabel('Record type').selectOption('experiment')
    const file = page.waitForEvent('download')
    await button('Run package').first().click()
    expect((await file).suggestedFilename()).toContain('.zip')
    await page.screenshot({ path: info.outputPath('reports.png') })
    await button('Dashboard').click()
    await expect(page.getByText('Latest measurements')).toBeVisible()
    await page.screenshot({ path: info.outputPath('overview.png'), animations: 'disabled', fullPage: true })
    await button('Switch to dark theme').click()
    await page.screenshot({ path: info.outputPath('dashboard-dark.png'), animations: 'disabled' })
    await button('Switch to light theme').click()
  }
  await button('Research Memory').click()
  await expect(page.getByText('Knowledge and provenance').first()).toBeVisible()
  await button('Accept').first().click()
  await button('Optimization Lab').click()
  await page.getByText('Plan a new study').click()
  await expect(page.getByLabel('Candidate algorithm')).toBeVisible()
  await button('Hypothesis Lab').click()
  await expect(page.getByText('Generate a new candidate')).toBeVisible()
  await button('Code Repair Lab').click()
  await expect(page.getByText('Repair history')).toBeVisible()
  await button('Agent Activity').click()
  await page.setViewportSize({ width: 390, height: 844 })
  await expect(page.getByText('Supervisor plan')).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
  await page.screenshot({ path: info.outputPath('activity.png') })
  expect(errors).toEqual([])
})
