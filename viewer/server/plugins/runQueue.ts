import { queueState } from '../utils/runQueue'

// Loaded at start: the queue listens for the end of every run, also one started with "Start" before anyone opened it.
export default defineNitroPlugin(() => {
  void queueState()
})
