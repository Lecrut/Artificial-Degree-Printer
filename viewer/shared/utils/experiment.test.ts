import { describe, expect, test } from 'bun:test'
import { EXPERIMENT_NAME, experimentName } from './experiment'

const DAY = new Date('2026-12-02T10:00:00Z')

describe('experimentName', () => {
  test('date, then the first long words of the title without Polish letters', () => {
    expect(experimentName('Uczenie ze wzmocnieniem (Q-Learning) w grach: kółko i krzyżyk', DAY)).toBe('2026-12-02_uczenie-wzmocnieniem-learning-grach')
    expect(experimentName('Łódź, źródła żółci', DAY)).toBe('2026-12-02_lodz-zrodla-zolci')
  })

  test('a title without words still gets a valid name', () => {
    expect(experimentName('?!', DAY)).toBe('2026-12-02_eksperyment')
  })

  test('every generated name passes the check the server makes', () => {
    for (const title of ['A* na siatce', 'FedProx vs FedAvg', '', 'Ąę']) expect(EXPERIMENT_NAME.test(experimentName(title, DAY))).toBe(true)
    expect(EXPERIMENT_NAME.test('2026-12-02_../etc')).toBe(false)
  })
})
