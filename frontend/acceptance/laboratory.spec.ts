import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
test('reproduction studio with synthetic paper and dataset', async ({ page }, info) => {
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
  const histogram = page.getByRole('group', { name: 'Histogram' })
  await expect(histogram.getByRole('img', { name: /observations/ }).first()).toBeVisible()
  for (const name of ['Pearson correlations', 'Data preview']) {
    const region = page.getByRole('region', { name })
    await expect(region).toHaveAttribute('tabindex', '0')
    await region.focus()
    await expect(region).toBeFocused()
  }
  await page.evaluate(() => scrollTo(0, 0))
  await page.screenshot({ path: info.outputPath('dataset.png') })
  await button('Open studio').click()
  await page.getByLabel('Initial algorithm').selectOption('knn')
  await page.getByLabel('Feature scaling').selectOption('none')
  await page.screenshot({ path: info.outputPath('studio.png') })
  await button('Generate plan').click()
  await expect(page.getByText('9 · Python and validation')).toBeVisible()
  await page.getByRole('combobox', { name: 'Algorithm', exact: true }).selectOption('decision_tree')
  await expect(button('Approve version')).toBeDisabled()
  await button('Generate and validate code').click()
  await expect(page.getByRole('heading', { name: 'Reproduction · v2' })).toBeVisible()
  await expect(page.getByText(/Reviewed configuration SHA-256/)).toBeVisible()
  await expect(page.locator('.cm-editor')).toBeVisible()
  await page.locator('.cm-editor').scrollIntoViewIfNeeded()
  await page.screenshot({ path: info.outputPath('code.png') })
  await expect(button('Queue approved run')).toBeDisabled()
  if (process.env.RUN_LAB_INTEGRATION === '1') {
    await page.getByLabel(/I reviewed the data/).check()
    await button('Approve version').click()
    await button('Queue approved run').click()
    await expect(page.getByText('Waiting for the dedicated worker')).toBeVisible()
    await expect(page.getByText('Measured metrics', { exact: true })).toBeVisible({ timeout: 30000 })
    await expect(page.getByText('Confusion matrix', { exact: true })).toBeVisible()
    await page.getByText('Measured metrics', { exact: true }).scrollIntoViewIfNeeded()
    await page.screenshot({ path: info.outputPath('results.png') })
    await button('Verify claim').click()
    await expect(page.getByText('Verification outcome')).toBeVisible()
    await expect(page.locator('.lab3 .inconclusive').first()).toBeVisible()
    await page.screenshot({ path: info.outputPath('verification.png') })
    const download = page.waitForEvent('download')
    await page.locator('.lab3 a').getByText('PDF').click()
    expect((await download).suggestedFilename()).toBe('verification.pdf')
    await page.setViewportSize({ width: 390, height: 844 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
    await page.screenshot({ path: info.outputPath('verification-mobile.png') })
  }
  expect(errors).toEqual([])
})
