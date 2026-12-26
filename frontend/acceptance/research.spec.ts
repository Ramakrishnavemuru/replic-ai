import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'

test('advanced research from PDFs to a saved discovery', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.goto('/')
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  await button('Create account').click()
  await page.getByLabel('Email', { exact: true }).fill('research' + Date.now() + '@example.org')
  await page.getByLabel('Password', { exact: true }).fill('synthetic study fixture')
  await button('Create account').click()
  await button('New workspace').click()
  await page.getByLabel('Workspace name').fill('Performance review')
  await button('Create workspace').click()
  await button('Research Workspaces').click()
  await button('Open workspace').click()
  await page.getByLabel('Choose PDF files').setInputFiles(
    [94, 89].map((score) => ({
      name: 'trial' + score + '.pdf',
      mimeType: 'application/pdf',
      buffer: execFileSync(
        process.env.REPLICAI_TEST_PYTHON || '.venv/bin/python',
        [
          '-c',
          'import sys;from backend.tests.phase_fixture import pdf;sys.stdout.buffer.write(pdf("Synthetic Trial ' +
            score +
            '",score=' +
            score +
            '))',
        ],
        { cwd: '..' },
      ),
    })),
  )
  await expect(page.locator('.paperRow .completed')).toHaveCount(2, { timeout: 30000 })
  const w = await page.getByLabel('Active project').inputValue()
  await expect
    .poll(
      async () => (await (await page.request.get('/api/v1/workspaces/' + w + '/index-stats')).json()).indexed,
      { timeout: 40000 },
    )
    .toBe(2)
  await button('Grid').click()
  await expect(page.locator('.shelf.Grid article')).toHaveCount(2)
  await expect
    .poll(() =>
      page
        .locator('.cover img')
        .first()
        .evaluate((el) => (el as HTMLImageElement).naturalWidth),
    )
    .toBeGreaterThan(0)
  if (await button('Dismiss notification').isVisible()) await button('Dismiss notification').click()
  await page.screenshot({ path: info.outputPath('grid.png'), animations: 'disabled' })
  await button('Quick look').first().click()
  await expect(page.getByRole('dialog')).toContainText('claims')
  await page.keyboard.press('Escape')
  await button('Table').click()
  await page.locator('.shelf input').first().check()
  await page.locator('.shelf input').last().check()
  await button('Compare selection').click()
  await expect(page.locator('.rpPicker input:checked')).toHaveCount(2)
  const commands = button('Search the lab and commands')
  await commands.focus()
  await page.keyboard.press('Control+k')
  await expect(page.getByRole('combobox', { name: 'Search the lab', exact: true })).toBeFocused()
  await page.keyboard.type('Synthetic Trial')
  await expect(page.getByRole('listbox')).toContainText('Synthetic Trial 94')
  await page.screenshot({ path: info.outputPath('palette.png'), animations: 'disabled' })
  await page.keyboard.press('Escape')
  await expect(commands).toBeFocused()

  await button('Research Assistant').click()
  await page.getByLabel('Search strategy').selectOption('hybrid')
  await page.getByLabel('Research question').fill('What accuracy did the classifier report?')
  await button('Ask collection').click()
  const reply = page.locator('.reply').first()
  await expect(reply).toContainText('accuracy', { timeout: 15000 })
  if (process.env.TEST_VECTORS === 'true') await expect(reply).toContainText('vector')
  await reply.locator('.citation').first().click()
  await expect
    .poll(() => page.getByAltText(/Cited PDF page/).evaluate((el) => (el as HTMLImageElement).naturalWidth))
    .toBeGreaterThan(0)
  await page.screenshot({ path: info.outputPath('citation.png'), animations: 'disabled' })
  await button('Close source').click()
  await page.screenshot({ path: info.outputPath('assistant.png') })
  await button('Knowledge Graph').click()
  await expect(page.locator('.networkCanvas canvas').first()).toBeVisible()
  await expect(page.getByRole('img', { name: 'Scientific network' })).toBeVisible()
  await button('Zoom graph in').click()
  await button('Fit graph').click()
  await page.getByLabel('Graph layout').selectOption('circle')
  await page.getByLabel('Inspect entity', { exact: true }).selectOption({ index: 1 })
  await expect(button('Expand node')).toBeVisible()
  await page.getByLabel('Relationship type', { exact: true }).selectOption({ index: 1 })
  await expect(page.locator('.graphGrid aside .citation').first()).toBeVisible()
  await page.getByLabel('Relationship type', { exact: true }).selectOption('')
  await page.getByLabel('Graph layout').selectOption('auto')
  await expect(page.locator('.miniMap')).toBeVisible()
  await page.locator('.miniMap').click()
  await page.screenshot({ path: info.outputPath('collection.png'), animations: 'disabled' })
  await page.getByRole('combobox', { name: 'Scientific entity type', exact: true }).selectOption('Dataset')
  await expect(page.locator('.graphGrid aside')).toContainText('Example Set')
  await page.locator('.graphGrid aside .textButton').first().click()
  await expect(page.locator('.graphGrid aside .citation').first()).toBeVisible()
  await page.screenshot({ path: info.outputPath('network.png') })
  await button('Paper Comparison').click()
  const select = async () => {
    await page.getByLabel('Synthetic Trial 94', { exact: true }).check()
    await page.getByLabel('Synthetic Trial 89', { exact: true }).check()
  }
  await select()
  await button('Generate comparison').click()
  await expect(page.locator('.matrix')).toContainText('94%')
  await expect(page.locator('.matrix')).toContainText('89%')
  await expect(page.getByText('Reported measurements require reconciliation').first()).toBeVisible()
  await page.screenshot({ path: info.outputPath('comparison.png') })
  await button('Research Gaps').click()
  await select()
  await button('Analyze gaps').click()
  await expect(page.locator('.opportunity').first()).toBeVisible()
  await page.getByLabel('Gap category').selectOption('evaluation')
  const reporting = page.locator('.opportunity').filter({
    has: page.getByText('Statistical reporting', { exact: true }),
  })
  await expect(reporting).toBeVisible()
  await reporting.getByRole('button', { name: 'Accept suggestion', exact: true }).click()
  await expect(reporting.locator('.accepted')).toBeVisible()
  await page.screenshot({ path: info.outputPath('gaps.png') })
  await button('Research Discovery').click()
  await page.getByLabel('Research search').fill('Synthetic')
  await page.getByRole('combobox', { name: 'Provider', exact: true }).selectOption('crossref')
  await button('Search research').click()
  await expect(page.getByText('Synthetic discovery', { exact: true })).toBeVisible()
  await button('Save paper').first().click()
  await button('Saved papers (1)').click()
  await expect(page.locator('.opportunity')).toHaveCount(1)
  await page.setViewportSize({ width: 390, height: 850 })
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
  expect(errors).toEqual([])
})
