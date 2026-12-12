import { readDraft } from '../../utils/thesisComments'

/** The draft review of one run (the thesis tab): comments and the corrected LaTeX. */
export default defineEventHandler(event => readDraft(getRouterParam(event, 'key') ?? ''))
