import { test, expect } from '@playwright/test'

test('real API: every workspace navigation entry opens a distinct route', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('response', (response) => {
    if (response.status() >= 500 || response.status() === 404) {
      errors.push(response.status() + ' ' + new URL(response.url()).pathname)
    }
  })
  await page.goto('/')
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  await button('Create account').click()
  await page.getByLabel('Email', { exact: true }).fill('nav' + Date.now() + '@example.org')
  await page.getByLabel('Password', { exact: true }).fill('synthetic navigation fixture')
  await button('Create account').click()
  await button('New workspace').click()
  await page.getByLabel('Workspace name').fill('Navigation check')
  await button('Create workspace').click()
  await button('Collapse sidebar').click()
  await expect(button('Expand sidebar')).toBeVisible()
  await button('Expand sidebar').click()
  await button('Switch to dark theme').click()
  await page.setViewportSize({ width: 1280, height: 800 })
  const menu = page.getByRole('navigation', { name: 'Workspace' })
  const names = await menu.getByRole('button').allTextContents()
  expect(names.length).toBe(32)
  expect(new Set(names).size).toEqual(names.length)
  for (const name of names) {
    const link = menu.getByRole('button', { name, exact: true })
    await link.click()
    await expect(link).toHaveAttribute('aria-current', 'page')
    await expect(page.locator('main h1')).toHaveText(name)
    await expect.poll(() => decodeURIComponent(new URL(page.url()).hash.slice(1))).toBe(name)
  }
  await page.reload()
  await expect(page.locator('main h1')).toHaveText(names[names.length - 1])
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
  await page.getByLabel('Active project').selectOption({ index: 1 })
  await page.setViewportSize({ width: 390, height: 844 })
  await button('Toggle navigation').click()
  await expect(button('Hypothesis Lab')).toBeVisible()
  await button('Hypothesis Lab').click()
  await expect(button('Toggle navigation')).toHaveAttribute('aria-expanded', 'false')
  for (const name of names) {
    await menu.getByRole('button', { name, exact: true }).click()
    await expect(page.locator('main h1')).toHaveText(name)
    await expect(page.locator('main .skeleton')).toHaveCount(0)
    expect
      .soft(await page.evaluate(() => document.documentElement.scrollWidth), name)
      .toBeLessThanOrEqual(390)
  }
  expect(errors).toEqual([])
})
