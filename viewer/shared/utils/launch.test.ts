import { describe, expect, test } from 'bun:test'
import { finishRequest, launchArgs, launchProviders, normalizeTasks, parallelOf, splitRuns, taskKey } from './launch'

describe('launch', () => {
  test('the cloud machine offers only the proxy and Gemini, the proxy first', () => {
    expect(launchProviders(true)).toEqual(['cabbage', 'google'])
    expect(launchProviders(false)[0]).toBe('ollama')
  })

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
    const thesis = { name: '2026-12-02_x', title: 'X', topic: '', document: 'paper' as const, language: 'pl' as const, exclude: [], marks: {} }
    expect(launchArgs({ tasks: ['1'], provider: 'mock', template: 'paper_ieee', askHuman: true, thesis }))
      .toEqual(['main.py', '--provider', 'mock', '--experiment', '2026-12-02_x', '--ask-human'])
  })
})

describe('calls at once', () => {
  test('the number becomes --parallel for every kind of run and stays when a run is split or finished', () => {
    const request = { tasks: ['1' as const, '2' as const], provider: 'cabbage' as const, template: null, askHuman: true, parallel: 3 }
    expect(launchArgs(request)).toEqual(['main.py', '--provider', 'cabbage', '--benchmark-task', '1,2', '--ask-human', '--parallel', '3'])
    expect(launchArgs({ ...request, tasks: [], experiment: '2026-12-02_x' }, '/runs/x').slice(-2)).toEqual(['--parallel', '3'])
    expect(splitRuns(request).map(r => r.parallel)).toEqual([3, 3])
    expect(finishRequest(request).parallel).toBe(3)
  })

  test('is one to five, one when not given', () => {
    expect([undefined, null, 1, 5].map(parallelOf)).toEqual([1, 1, 1, 5])
    expect([0, 6, 2.5, '3', NaN].map(parallelOf)).toEqual([null, null, null, null, null])
  })
})

describe('splitRuns', () => {
  test('puts every suite task in its own queue item, in suite order', () => {
    const runs = splitRuns({ tasks: ['3', '1'], provider: 'cabbage', template: null, askHuman: false })
    expect(runs.map(r => r.tasks)).toEqual([['1'], ['3']])
    expect(runs.every(r => r.provider === 'cabbage')).toBe(true)
  })

  test('keeps an own thesis and a resumed run whole', () => {
    const thesis = { tasks: [], provider: 'mock' as const, template: null, thesis: { name: '2026-12-04_x', title: 'X', topic: 't', document: 'inzynierska' as const, language: 'pl' as const, exclude: [], marks: {} } }
    expect(splitRuns(thesis)).toEqual([thesis])
    const resumed = { tasks: ['2' as const], provider: 'mock' as const, template: null, resume: { source: 'results' as const, ref: 'current' } }
    expect(splitRuns(resumed)).toEqual([resumed])
  })
})

describe('resuming an own thesis and the author\'s edits', () => {
  test('an experiment resumes from its folder, with the author\'s edits when given', () => {
    const request = { tasks: [], provider: 'mock' as const, template: null, experiment: '2026-12-02_x', resume: { source: 'results' as const, ref: 'current' } }
    expect(launchArgs(request, '/runs/x')).toEqual(['main.py', '--provider', 'mock', '--experiment', '2026-12-02_x', '--resume-from', '/runs/x'])
    expect(launchArgs({ tasks: ['2'], provider: 'mock', template: null }, '/runs/02', '/fb/1'))
      .toEqual(['main.py', '--provider', 'mock', '--benchmark-task', '2', '--resume-from', '/runs/02', '--author-feedback', '/fb/1'])
    expect(splitRuns(request)).toEqual([request])
  })
})

describe('finishRequest', () => {
  test('a stopped own thesis is resumed as its experiment, a suite task as itself', () => {
    const thesis = { name: '2026-12-02_x', title: 'X', topic: 'T', document: 'paper' as const, language: 'pl' as const, exclude: [], marks: {} }
    expect(finishRequest({ tasks: [], provider: 'mock', template: null, thesis }))
      .toEqual({ tasks: [], provider: 'mock', template: null, thesis: null, experiment: '2026-12-02_x', resume: { source: 'live', ref: 'current' } })
    expect(finishRequest({ tasks: ['2'], provider: 'mock', template: null }).resume).toEqual({ source: 'live', ref: 'current' })
  })
})
