import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
test('real API: synthetic repair, optimization and hypothesis review', async ({ page }, info) => {
  test.skip(
    process.env.RUN_LAB_INTEGRATION !== '1' || process.env.LAB_ISOLATED !== '1',
    'Requires disposable phase server and rootless worker',
  )
  test.setTimeout(220000)
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  await page.goto('/')
  await button('Create account').click()
  await page.getByLabel('Email', { exact: true }).fill('lab' + Date.now() + '@example.org')
  await page.getByLabel('Password', { exact: true }).fill('synthetic study fixture')
  await button('Create account').click()
  await button('New workspace').click()
  await page.getByLabel('Workspace name').fill('Controlled KNN study')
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
  await page
    .getByLabel('Choose PDF files')
    .setInputFiles({
      name: 'related.pdf',
      mimeType: 'application/pdf',
      buffer: execFileSync(
        process.env.REPLICAI_TEST_PYTHON || '.venv311/bin/python',
        [
          '-c',
          'import sys;from backend.tests.phase_fixture import pdf;sys.stdout.buffer.write(pdf("Related study",score=87,extra="Limitations. Only one dataset was used."))',
        ],
        { cwd: '..' },
      ),
    })
  await expect(page.locator('.paperRow .completed')).toHaveCount(2, { timeout: 30000 })
  await button('Dataset Library').click()
  await page.getByLabel('Source paper').selectOption({ index: 2 })
  await page.getByLabel('Testable claim').selectOption({ index: 1 })
  await page.getByLabel('Dataset name').fill('Example Set')
  await page.getByLabel('Target column').fill('y')
  await page.getByLabel('Choose tabular file').setInputFiles({
    name: 'sample.csv',
    mimeType: 'text/csv',
    buffer: Buffer.from(
      'x,z,y\n' +
        Array.from({ length: 40 }, (_, i) => i + ',' + ((i * 17) % 23) + ',' + Number(i >= 30)).join('\n'),
    ),
  })
  await button('Upload and analyze').click()
  await expect(page.getByText('Quality overview')).toBeVisible()
  await expect(page.getByLabel('Histogram')).toBeVisible()
  await button('Autonomous Research').click()
  await page.getByLabel('Research objective').fill('Compare the reported synthetic accuracy and methods')
  await page.getByLabel('Workflow type').selectOption('complete')
  await page.locator('.sourceChoices input').last().check()
  await page.locator('.sourceChoices input').first().check()
  await page.getByRole('combobox', { name: 'Scientific claim', exact: true }).selectOption({ index: 1 })
  await page.getByRole('combobox', { name: 'Dataset', exact: true }).selectOption({ index: 1 })
  await expect(page.getByLabel('Frozen version')).toContainText('40 rows')
  await page.getByText('Optional baseline settings').click()
  await page
    .locator('[name=settings]')
    .fill(
      JSON.stringify({
        algorithm: 'knn',
        features: ['x', 'z'],
        hyperparameters: { n_neighbors: 20 },
        split_configuration: { strategy: 'stratified', random_seed: 42 },
        preprocessing: { balance: 'under' },
        evaluation_metrics: ['accuracy', 'balanced_accuracy'],
        verification_tolerance: { accuracy: 0.02, balanced_accuracy: 0.02 },
      }),
    )
  await page.getByLabel('Study trials').fill('3')
  await page.getByLabel('Study seconds').fill('600')
  await page.getByLabel('Sampler').selectOption('grid')
  await page
    .locator('[name=candidates]')
    .fill(JSON.stringify([1, 3, 7].map((n_neighbors) => ({ hyperparameters: { n_neighbors } }))))
  await page.getByLabel('Objective metric').fill('accuracy')
  await button('Create research plan').click()
  await button('Start workflow').click()
  // Emulate the test owner only on the local phase fixture. Each independent gate must be visible and disabled before review.
  const gate = async (kind: string, count: number) => {
    await expect(button('Review request')).toBeVisible({ timeout: 60000 })
    await button('Review request').click()
    const act = button('Approve frozen request')
    await expect(act).toBeDisabled()
    await expect(page.locator('.auto .eyebrow').last()).toContainText(kind)
    const selector = page.getByLabel('Review operation')
    await expect(selector.locator('option')).toHaveCount(count)
    for (let i = 0; i < count; i++) {
      await selector.selectOption({ index: i })
      await expect(selector.locator('option:checked')).toContainText('validated')
      await expect(page.locator('.auto .codeFrame')).toBeAttached()
      if (i === 0) await page.getByText('Python source', { exact: true }).click()
      await expect(page.locator('.auto .cm-content')).toContainText('Reviewed configuration SHA-256')
    }
    await page.getByLabel(/I reviewed all/).check()
    await act.click()
    await expect(act).toHaveCount(0)
    await button('Agent Activity').click()
  }
  await gate('experiment execution', 1)
  await expect(button('Review request')).toBeVisible({ timeout: 40000 })
  await button('Code Repair Lab').click()
  await expect(page.locator('.repairGrid .cm-editor')).toHaveCount(2)
  await expect(page.locator('.diffLines .added').last()).toBeAttached()
  await button('Recheck contract').click()
  await expect(page.getByText('Latest validation response')).toBeVisible()
  await page.locator('.repairGrid').scrollIntoViewIfNeeded()
  await page.screenshot({ path: info.outputPath('repair.png') })
  await gate('modified code', 1)
  await gate('optimization study', 4)
  await gate('final evaluation', 1)
  await expect(button('Open research report')).toBeVisible({ timeout: 45000 })
  await button('Optimization Lab').click()
  await expect(page.getByLabel('Inspect trial')).toBeVisible()
  await page.getByLabel('Horizontal axis').selectOption('time')
  await page.getByLabel('Inspect trial').selectOption({ index: 1 })
  await page.locator('.trialFigure').scrollIntoViewIfNeeded()
  await page.screenshot({ path: info.outputPath('optimization.png') })
  await page.getByLabel('Horizontal axis').selectOption('param:n_neighbors')
  await button('Hypothesis Lab').click()
  await expect(page.locator('.hypCard')).toContainText('Success criteria')
  await page.screenshot({ path: info.outputPath('hypothesis.png') })
  await button('accepted for investigation').click()
  await button('Register design for approval').click()
  await expect(button('Approve frozen request')).toBeDisabled()
  await button('Reject').click()
  await expect(button('Approve frozen request')).toHaveCount(0)
  expect(errors).toEqual([])
})
