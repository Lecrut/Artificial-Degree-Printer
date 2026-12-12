import { writeDraft } from '../../utils/thesisComments'

/** The draft review of one run, replaced as a whole (`{ comments, file }`); an empty one clears it. */
export default defineEventHandler(async (event) => writeDraft(getRouterParam(event, 'key') ?? '', await readBody(event)))
