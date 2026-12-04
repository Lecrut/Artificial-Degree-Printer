import { describe, expect, test } from 'bun:test'
import { launchArgs, normalizeTasks, splitRuns, taskKey } from './launch'

describe('launch', () => {
  test('tasks come out in suite order, without repeats and unknown keys', () => {
    expect(normalizeTasks(['2', '1', '2', 'x'])).toEqual(['1', '2'])
    expect(normalizeTasks([])).toEqual([])
  })

  test('several tasks are one comma-separated --benchmark-task', () => {
    expect(launchArgs({ tasks: ['2', '1'], provider: 'ollama', template: null }))
      .toEqual(['main.py', '--provider', 'ollama', '--benchmark-task', '1,2'])
  })

  test('the university proxy is a provider like the others', () => {
    expect(launchArgs({ tasks: ['3'], provider: 'cabbage', template: null }))
      .toEqual(['main.py', '--provider', 'cabbage', '--benchmark-task', '3'])
  })

  test('a resume folder becomes --resume-from', () => {
    expect(launchArgs({ tasks: ['1'], provider: 'ollama', template: null }, '/runs/01'))
      .toEqual(['main.py', '--provider', 'ollama', '--benchmark-task', '1', '--resume-from', '/runs/01'])
  })

  test('the suite key comes from the task folder name', () => {
    expect(taskKey('01_rl_tictactoe')).toBe('1')
    expect(taskKey('04_federated_learning')).toBe('4')
    expect(taskKey('09_x')).toBeNull()
    expect(taskKey('_evolved_adk_state')).toBeNull()
  })

  test('the template is passed when chosen', () => {
    expect(launchArgs({ tasks: ['3'], provider: 'mock', template: 'paper_ieee' }))
      .toEqual(['main.py', '--provider', 'mock', '--benchmark-task', '3', '--template', 'paper_ieee'])
  })

  test('asking the author is one flag, for a benchmark and for an own thesis', () => {
    expect(launchArgs({ tasks: ['1'], provider: 'mock', template: null, askHuman: true }))
      .toEqual(['main.py', '--provider', 'mock', '--benchmark-task', '1', '--ask-human'])
    const thesis = { name: '2026-12-02_x', title: 'X', topic: '', document: 'paper' as const }
    expect(launchArgs({ tasks: ['1'], provider: 'mock', template: 'paper_ieee', askHuman: true, thesis }))
      .toEqual(['main.py', '--provider', 'mock', '--experiment', '2026-12-02_x', '--ask-human'])
  })
})

describe('splitRuns', () => {
  test('puts every suite task in its own queue item, in suite order', () => {
    const runs = splitRuns({ tasks: ['3', '1'], provider: 'cabbage', template: null, askHuman: false })
    expect(runs.map(r => r.tasks)).toEqual([['1'], ['3']])
    expect(runs.every(r => r.provider === 'cabbage')).toBe(true)
  })

  test('keeps an own thesis and a resumed run whole', () => {
    const thesis = { tasks: [], provider: 'mock' as const, template: null, thesis: { name: '2026-12-04_x', title: 'X', topic: 't', document: 'inzynierska' as const } }
    expect(splitRuns(thesis)).toEqual([thesis])
    const resumed = { tasks: ['2' as const], provider: 'mock' as const, template: null, resume: { source: 'results' as const, ref: 'current' } }
    expect(splitRuns(resumed)).toEqual([resumed])
  })
})
