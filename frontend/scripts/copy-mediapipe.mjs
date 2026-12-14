import { copyFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const frontend = join(dirname(fileURLToPath(import.meta.url)), '..')
const source = join(frontend, 'node_modules', '@mediapipe', 'tasks-vision', 'wasm')
const destination = join(frontend, 'public', 'mediapipe')
mkdirSync(destination, { recursive: true })
for (const name of ['vision_wasm_internal', 'vision_wasm_nosimd_internal']) {
  for (const extension of ['js', 'wasm']) {
    const file = `${name}.${extension}`
    copyFileSync(join(source, file), join(destination, file))
  }
}
