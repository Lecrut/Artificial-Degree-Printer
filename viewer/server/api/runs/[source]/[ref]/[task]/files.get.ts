import { sourceFromParams, taskFromParams } from '../../../../../utils/params'
import { readFiles } from '../../../../../utils/runBundle'

/** Only the thesis files of a run (text, results, figures, PDF): the live Praca tab reads them again as the run moves on. */
export default defineEventHandler(event => readFiles(sourceFromParams(event), taskFromParams(event)))
