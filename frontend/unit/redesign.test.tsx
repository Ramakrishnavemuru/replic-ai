import { afterEach, it, expect } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { changedLines } from '../src/lab/Investigations'
import { LogView } from '../src/lab/Experiments'
import ScientificText from '../src/lab/ScientificText'
import { Evaluations } from '../src/lab/StudiesArchive'
import { Distribution, Series } from '../src/lab/Visuals'

afterEach(cleanup)
it('maps each side of a multi-hunk repair to its own source line numbers', () => {
  expect(
    changedLines('--- original\n+++ proposed\n@@ -1,3 +1,4 @@\n a\n-b\n+x\n+y\n c\n@@ -9 +10 @@\n-old\n+new'),
  ).toEqual([
    [2, 9],
    [2, 3, 10],
  ])
})
it('renders equations and scientific tables without loading links, raw HTML or images', () => {
  const { container } = render(
    <ScientificText
      text={
        '$x^2$\n\n|Units|\n|---|\n|kg|\n\n![remote](https://example.org/x) [source](https://example.org)\n\n<script>ignored()</script>'
      }
    />,
  )
  expect(container.querySelector('math')).toBeTruthy()
  expect(screen.getByRole('cell').textContent).toBe('kg')
  expect(container.querySelector('a,img,script')).toBeNull()
})
it('filters the recorded log by keyword and text without calculating progress', () => {
  render(<LogView text={'ERROR second\nINFO second\nWARN first'} />)
  fireEvent.change(screen.getByRole('combobox'), { target: { value: 'INFO' } })
  expect(screen.getByText('INFO second')).toBeTruthy()
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'first' } })
  expect(screen.getByText('No matching log lines')).toBeTruthy()
})
it('makes sample scope and the review boundary visible for policy cases', () => {
  render(<Evaluations retrieval={<p>Study</p>} />)
  fireEvent.click(screen.getByRole('button', { name: 'Policy tests' }))
  expect(screen.getByText(/Unreviewed policy tests/)).toBeTruthy()
  expect(screen.getAllByText(/n = 13/)).toHaveLength(2)
})
it('allows keyboard exploration of actual observations and retains zeroes', () => {
  render(
    <>
      <Distribution
        entries={[
          ['complete', 0],
          ['waiting', 2],
        ]}
        label="Rows"
      />
      <Series
        label="Values"
        points={[
          { name: 'First', value: 0 },
          { name: 'Second', value: 2 },
        ]}
      />
    </>,
  )
  fireEvent.focus(screen.getByRole('button', { name: 'First 0' }))
  expect(screen.getByText('First · 0')).toBeTruthy()
  fireEvent.focus(screen.getByRole('button', { name: /waiting/ }))
  expect(screen.getByText('100%')).toBeTruthy()
})
