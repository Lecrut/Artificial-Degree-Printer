import { describe, expect, test } from 'bun:test'
import { githubRepo, intakePath } from './intake'

describe('githubRepo', () => {
  test('takes a public repository in the forms GitHub shows it', () => {
    expect(githubRepo('https://github.com/owner/repo')).toBe('https://github.com/owner/repo.git')
    expect(githubRepo(' https://github.com/owner/my.repo.git/ ')).toBe('https://github.com/owner/my.repo.git')
  })
  test('refuses other hosts, deeper paths, ssh and dot-only names', () => {
    expect(githubRepo('https://gitlab.com/owner/repo')).toBeNull()
    expect(githubRepo('https://github.com/owner/repo/tree/main')).toBeNull()
    expect(githubRepo('git@github.com:owner/repo.git')).toBeNull()
    expect(githubRepo('https://github.com/../repo')).toBeNull()
    expect(githubRepo('https://github.com/owner/repo --upload-pack=x')).toBeNull()
  })
})

describe('intakePath', () => {
  test('keeps the folders of a dropped file', () => {
    expect(intakePath('src\\model.py')).toBe('src/model.py')
    expect(intakePath('./data/games.csv')).toBe('data/games.csv')
  })
  test('refuses a path out of the project', () => {
    expect(intakePath('../evil.py')).toBeNull()
    expect(intakePath('/etc/passwd')).toBeNull()
    expect(intakePath('C:/x.py')).toBeNull()
    expect(intakePath('')).toBeNull()
  })
})
