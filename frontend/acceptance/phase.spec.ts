import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
test('workspace to source-backed claim review and dashboard', async ({ page }, testInfo) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  const fixture = execFileSync(
    process.env.REPLICAI_TEST_PYTHON || '.venv/bin/python',
    ['-c', 'import sys;from backend.tests.phase_fixture import pdf;sys.stdout.buffer.write(pdf())'],
    { cwd: '..' },
  )
  await page.goto('/')
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({ path: testInfo.outputPath('login.png'), animations: 'disabled' })
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  await button('Create account').click()
  await expect(page.getByRole('alert')).toContainText('valid email')
  await page.getByLabel('Email', { exact: true }).fill('browser' + Date.now() + '@example.com')
  await page.getByLabel('Password', { exact: true }).fill('a secure temporary test credential')
  await button('Create account').click()
  await expect(button('Dashboard')).toBeVisible()
  expect(await page.evaluate(() => document.cookie)).not.toContain('replicai_session')
  await button('New workspace').click()
  await page.getByLabel('Workspace name').fill('Evidence review')
  await page.getByLabel('Research topic').fill('Model assessment')
  await button('Create workspace').click()
  await button('Research Workspaces').click()
  await button('Open workspace').click()
  await page
    .getByLabel('Choose PDF files')
    .setInputFiles({ name: 'document.pdf', mimeType: 'application/pdf', buffer: fixture })
  await expect(page.locator('.paperRow .completed')).toBeVisible({ timeout: 20000 })
  await button('Preview').click()
  await expect(page.getByRole('heading', { name: 'Synthetic Research Study' })).toBeVisible()
  await expect(page.getByText(/Test Author/)).toBeVisible()
  await expect(page.getByText(/This synthetic document tests/)).toBeVisible()
  await page.getByLabel('Search extracted document text').fill('synthetic')
  await expect(page.locator('.outline mark').first()).toBeVisible()
  await page.getByLabel('Search extracted document text').clear()
  await button('Outline').click()
  await expect(page.locator('.outline')).toHaveCount(0)
  await button('Outline').click()
  await page.screenshot({ path: testInfo.outputPath('reader.png') })
  await button('Edit metadata').click()
  await page.getByLabel('Tags (comma separated)').fill('synthetic, review')
  await button('Save metadata').click()
  await expect(page.getByText(/User-edited fields/)).toBeVisible()
  await button('Page text').click()
  await expect(page.getByText(/Dataset name: Example Set/)).toBeVisible()
  await button('Tables').click()
  await expect(page.getByRole('cell', { name: '94%' })).toBeVisible()
  await button('Figures').click()
  await expect(page.getByRole('img', { name: /Synthetic diagram/ })).toBeVisible()
  await button('Claims').click()
  await expect(
    page.getByText('The synthetic classifier achieved 94% accuracy on Example Set.', { exact: true }),
  ).toHaveCount(2)
  await button('Page 2 · Results').click()
  await expect(page.getByText('Page 2 of 2')).toBeVisible()
  await expect
    .poll(() =>
      page.getByAltText('Original PDF page 2').evaluate((n) => (n as HTMLImageElement).naturalWidth),
    )
    .toBeGreaterThan(0)
  await page.screenshot({ path: testInfo.outputPath('claim.png'), fullPage: true })
  await button('Edit claim').click()
  await page.getByLabel('Claim statement').fill('Corrected synthetic claim with 94% accuracy.')
  await button('Save correction').click()
  await expect(page.getByText('Corrected synthetic claim with 94% accuracy.')).toBeVisible()
  await button('Accept extraction').click()
  await expect(page.locator('.claimReview .accepted')).toBeVisible()
  await button('Scientific Claims').click()
  await expect(page.getByText(/Not verified/)).toBeVisible()
  await button('Dashboard').click()
  await expect(
    page.locator('.labStats>div').filter({ hasText: 'Scientific claims' }).locator('strong'),
  ).toHaveText('1')
  await page.screenshot({ path: testInfo.outputPath('dashboard.png'), fullPage: true })
  await button('Workspace overview').click()
  await expect(page.getByText('Model assessment')).toBeVisible()
  await page.getByLabel('Trace a claim').selectOption({ index: 1 })
  await expect(button('View page 2').first()).toBeVisible()
  await button('Research Reports').click()
  await button('Inspect').first().click()
  await expect(
    page.getByText('Extracted claims require source and methodological review.').first(),
  ).toBeVisible()
  const pdfDownload = page.waitForEvent('download')
  await button('PDF').first().click()
  expect((await pdfDownload).suggestedFilename()).toContain('paper')
  await button('Operations').click()
  await expect(page.getByText('Processing and execution')).toBeVisible()
  await button('Evaluation').click()
  await expect(page.getByText('Hybrid + reranker').first()).toBeVisible()
  const results = page.getByRole('region', { name: 'Results by method' })
  await expect(results).toHaveAttribute('tabindex', '0')
  await results.focus()
  await results.press('ArrowRight')
  await expect.poll(() => results.evaluate((el) => el.scrollLeft > 0 || el.clientWidth >= el.scrollWidth)).toBe(true)
  await results.evaluate((el) => el.scrollTo(0, 0))
  await page.evaluate(() => scrollTo(0, 0))
  await page.screenshot({ path: testInfo.outputPath('evaluation.png') })
  await page.getByLabel('Comparison metric').selectOption('response_ms')
  const benchmarkDownload = page.waitForEvent('download')
  await button('Export CSV').click()
  expect((await benchmarkDownload).suggestedFilename()).toContain('retrieval')
  await button('Policy tests').click()
  await expect(page.getByText(/Unreviewed policy tests/)).toBeVisible()
  await button('Reproduction').click()
  await page.getByLabel('Recorded metric').selectOption('absolute_difference')
  await page.locator('.archiveChart button').last().click()
  await expect(page.locator('.selection')).toContainText('inconclusive')
  await page.screenshot({ path: testInfo.outputPath('archive.png') })
  await button('Switch to dark theme').click()
  await page.setViewportSize({ width: 390, height: 844 })
  await button('Dashboard').click()
  await expect(page.locator('.pulseStats strong').first()).toHaveText('1')
  await page.screenshot({ path: testInfo.outputPath('phone.png'), animations: 'disabled' })
  for (const name of [
    'Workspace overview',
    'Research Reports',
    'Operations',
    'Evaluation',
    'Dashboard',
    'Paper Library',
    'Scientific Claims',
    'Paper Analysis',
    'Settings',
  ]) {
    await button(name).click()
    await expect(page.getByRole('heading', { name, exact: true })).toBeVisible()
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  }
  expect(errors).toEqual([])
})
