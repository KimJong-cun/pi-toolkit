#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const manager = fileURLToPath(new URL('./pi-manager', import.meta.url));
const python = process.platform === 'win32' ? 'python.exe' : 'python3';
const result = spawnSync(python, ['-X', 'utf8', manager, ...process.argv.slice(2)], {stdio: 'inherit'});
if (result.error) console.error(result.error.message);
process.exitCode = result.status ?? 1;
