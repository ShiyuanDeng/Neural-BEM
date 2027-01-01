import path from 'node:path'
import fs from 'node:fs/promises'
import {pathToFileURL} from 'node:url'
const {W,SKILL_DIR,R}=process.env
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,'container_tools/artifact_tool_utils.mjs')).href)
let finalPath=path.join(W,'final',process.argv[2]+'.pptx')
const r=await finalizePresentation({
workspaceDir:W,candidatePath:path.join(W,'build','draft.pptx'),finalPath,
pythonExecutable:path.join(R,'python/bin/python'),
integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),
layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),
layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','2','--require-native-table-slide','5','--require-native-table-slide','6'],
requiredNativeTableOwnerSlides:[2,5,6],requiredNativeChartOwnerSlides:[1,3,4],materializeLiteralChartWorkbooks:true,
fontPolicy:{basis:'design',families:['Liberation Sans']},verifyArtifactToolImport:true,
receiptPath:path.join(W,'build',process.argv[2]+'.json')})
console.log(JSON.stringify(r).slice(0,300))
