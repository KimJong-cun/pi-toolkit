"""Offline integration tests. Never install into the user's Pi directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ManagerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.live = self.base / 'agent'
        self.env = dict(os.environ, PI_CODING_AGENT_DIR=str(self.live), TMP=str(self.base),
                        TEMP=str(self.base), TMPDIR=str(self.base), PI_CODEX_BASE_URL='https://example.invalid/v1')

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'pi-manager'), *args],
                                cwd=self.base, env=self.env, capture_output=True, encoding='utf8')
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stdout

    def test_install(self):
        self.cli('install', '--dry-run')
        self.assertFalse(self.live.exists())
        self.cli('install')
        self.assertNotIn('extensions', json.loads((self.live / 'settings.json').read_bytes()))
        self.assertIn('已写入 0', self.cli('install'))
        self.assertFalse((self.live / 'extensions/global-memory.ts').exists())
        self.cli('install', 'global-memory')
        self.assertTrue((self.live / 'extensions/global-memory.ts').exists())
        self.assertFalse((self.live / 'global-memory/routing.json').exists())

    def test_conflict_and_backup(self):
        self.live.mkdir()
        for name in ('AGENTS.md', 'settings.json', 'auth.json'):
            (self.live / name).write_text('mine')
        self.cli('install', 'all', fail=True)
        self.assertFalse((self.live / 'extensions').exists())
        self.cli('install', 'all', '--replace')
        self.assertEqual((self.live / 'settings.json').read_text(), 'mine')
        self.assertFalse((self.live / 'extensions/local-vault').exists())
        self.cli('backup')
        backup, = self.base.glob('pi-backup-*')
        self.assertTrue((backup / 'AGENTS.md').exists())
        self.assertFalse((backup / 'auth.json').exists())
        self.assertFalse((backup / 'settings.json').exists())

    def test_dlc(self):
        source = self.base / 'source'
        self.env['PI_DLC_DIR'] = str(source)
        folder = source / 'demo'
        files = folder / '.pi' / 'skills' / 'demo'
        files.mkdir(parents=True)
        info = dict(name='demo', version='1', description='example')
        (source / 'index.json').write_text(json.dumps([info]))
        (folder / 'manifest.json').write_text(json.dumps(info))
        (files / 'project.md').write_text('example')
        self.assertIn('demo', self.cli('dlc', 'list'))
        self.cli('dlc', 'install', 'demo', '--dry-run')
        self.assertFalse((self.base / '.pi').exists())
        self.cli('dlc', 'install', 'demo')
        self.assertIn('已写入 0', self.cli('dlc', 'install', 'demo'))
        project = self.base / '.pi/skills/demo/project.md'
        project.write_text('mine')
        self.cli('dlc', 'install', 'demo', '--replace', fail=True)
        self.assertEqual(project.read_text(), 'mine')
        self.cli('dlc', 'install', '../shared', fail=True)

    def test_setup(self):
        self.assertIn('models.json', self.cli('setup', '--dry-run'))
        self.env['PI_CODEX_BASE_URL'] = 'https://user@example.invalid'
        self.cli('setup', fail=True)
        self.assertFalse(self.live.exists())

    def test_symlink(self):
        self.live.mkdir()
        try:
            (self.live / 'agents').symlink_to(self.base, target_is_directory=True)
        except OSError:
            if os.name != 'nt':
                raise
            subprocess.run(['cmd.exe', '/d', '/c', 'mklink', '/J', str(self.live / 'agents'),
                            str(self.base)], check=True, capture_output=True)
            self.addCleanup((self.live / 'agents').rmdir)
        self.cli('install', 'agents', fail=True)
        self.assertFalse((self.base / 'worker.md').exists())


if __name__ == '__main__':
    unittest.main()
