import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const script = fileURLToPath(new URL('./ranking.py', import.meta.url));

export function pythonRanking(items, {artists, terms, votes}, counts, offset = 0) {
  const python = process.env.PYTHON_BIN || (process.platform === 'win32' ? 'python' : 'python3');
  const result = spawnSync(python, [script], {
    input: JSON.stringify({items, state: {artists, terms, votes}, counts, offset}),
    encoding: 'utf8',
    env: {...process.env, PYTHONIOENCODING: 'utf-8'},
    timeout: 5000,
    maxBuffer: 8 * 1024 * 1024
  });
  if (result.error || result.status !== 0) throw new Error('Python recommendation ranking failed');
  return JSON.parse(result.stdout);
}
