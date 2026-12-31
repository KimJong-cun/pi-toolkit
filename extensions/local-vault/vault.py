"""Pi local vault: Secret Service attributes follow jaraco/keyring's SecretService backend.
https://github.com/jaraco/keyring/blob/main/keyring/backends/SecretService.py
Never request unlock, accept arbitrary commands, or return a secret to Pi.
"""
import http.client
import importlib
import json
import re
import subprocess
import sys

import gi
gi.require_version('Secret', '1')
Secret = importlib.import_module('gi.repository.Secret')

NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,47}')
KINDS = ('note', 'github', 'apt-update')
SCHEMA = Secret.Schema.new('org.pi.LocalVault.v1', Secret.SchemaFlags.NONE,
                           {k: Secret.SchemaAttributeType.STRING for k in ('application', 'alias', 'kind')})


def consume(kind, value, target=''):
    if kind == 'github':
        if not re.fullmatch(r'[A-Za-z0-9_]+', value):
            return '令牌格式无效'
        # Fixed origin, TLS verification, no redirects or response body in tool output.
        conn = http.client.HTTPSConnection('api.github.com', timeout=12)
        try:
            conn.request('GET', '/user', headers={'Authorization': 'Bearer ' + value,
                                                  'User-Agent': 'pi-local-vault'})
            response = conn.getresponse()
            if response.status != 200:
                return f'GitHub HTTP {response.status}'
            profile = json.loads(response.read(262144))
            return 'GitHub 已认证，公开仓库数：' + str(int(profile['public_repos']))
        finally:
            conn.close()
    env = {'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'LANG': 'C.UTF-8', 'DEBIAN_FRONTEND': 'noninteractive'}
    if kind == 'apt-update' and not target:
        command = ['/usr/bin/apt-get', '-o', 'APT::Update::Error-Mode=any', 'update']
        success = '软件包索引已更新'
    elif kind == 'apt-install' and re.fullmatch(r'[a-z0-9][a-z0-9.+-]{0,126}[a-z0-9]', target):
        # apt-get can interpret a missing name as a pattern. Require an exact repository record.
        info = subprocess.run(['/usr/bin/apt-cache', 'show', '--', target], cwd='/', env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15)
        if info.returncode or b'Package: ' + target.encode() not in info.stdout.splitlines():
            return '未找到同名软件包'
        command = ['/usr/bin/apt-get', 'install', '-y', '--no-remove', '--no-upgrade', '--', target]
        success = '安装命令成功（不升级已安装包）'
    elif kind == 'service-logs' and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.@-]{0,119}\.service', target):
        command = ['/usr/bin/journalctl', '--no-pager', '--quiet', '-n', '30', '--unit=' + target]
        success = '没有日志'
    else:
        return '操作或参数无效'
    logs = kind == 'service-logs'
    result = subprocess.run(['/usr/bin/sudo', '-k', '-S', '-p', '', '--', *command], cwd='/', env=env,
                            input=(value + '\n').encode(), timeout=120,
                            stdout=subprocess.PIPE if logs else subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if result.returncode:
        return '操作失败，请检查认证、目标或软件源'
    if logs and result.stdout:
        text = result.stdout.decode(errors='replace').replace(value, '[已隐藏]')
        text = re.sub(r'(?i)^.*(?:password|passwd|secret|token|authorization|api[_-]?key|cookie|密码).*$',
                      '[敏感日志已隐藏]', text, flags=re.MULTILINE)
        return re.sub(r'[\x00-\x09\x0b-\x1f\x7f-\x9f]', '', text)[-8192:]
    return success


def main(action, alias='', kind='', target=''):
    if action != 'list' and not NAME.fullmatch(alias):
        return '别名无效'
    service = Secret.Service.get_sync(Secret.ServiceFlags.NONE, None)
    store = Secret.Collection.for_alias_sync(service, 'default', Secret.CollectionFlags.NONE, None)
    if not store or store.get_locked():
        return '默认密钥环不存在或已锁定，未尝试解锁'
    attrs = {'application': 'pi-local-vault-v1'}
    if action != 'list':
        attrs['alias'] = alias
    items = store.search_sync(SCHEMA, attrs, Secret.SearchFlags.ALL, None)
    if action == 'list':
        rows = [item.get_attributes() for item in items]
        for row in rows:
            if row.get('alias') == 'ubuntu' and row.get('kind') == 'apt-update':
                row['kind'] = 'apt-update / apt-install / service-logs'
        return '\n'.join(sorted(a['alias'] + ' · ' + a['kind'] for a in rows
                                if NAME.fullmatch(a.get('alias', '')) and a.get('kind') in (*KINDS, 'apt-update / apt-install / service-logs'))) or '暂无记录'
    if len(items) > 1 or any(item.get_locked() for item in items):
        return '记录冲突或已锁定'
    if action == 'add' and items:
        return '别名已存在，请用 /vault change 别名'
    if action != 'add' and not items:
        return '未找到记录'
    if action in ('add', 'change'):
        text = sys.stdin.buffer.read(16385)
        if not 0 < len(text) <= 16384 or any(c < 32 or c == 127 for c in text):
            return '只接受非空单行内容，最多 16384 字节'
        secret = Secret.Value.new(text.decode(), -1, 'text/plain')
        if action == 'change':
            if not items[0].set_secret_sync(secret, None):
                raise RuntimeError()
        elif kind in KINDS:
            attrs['kind'] = kind
            Secret.Item.create_sync(store, SCHEMA, attrs, 'Pi Vault: ' + alias, secret,
                                    Secret.ItemCreateFlags.NONE, None)
        else:
            raise ValueError()
        return '已保存'
    item = items[0]
    if action == 'delete':
        return '已删除' if item.delete_sync(None) else '删除失败'
    stored = item.get_attributes().get('kind')
    allowed = (kind in ('github', 'apt-update') and stored == kind and not target) or (
        alias == 'ubuntu' and stored == 'apt-update' and kind in ('apt-install', 'service-logs') and target)
    if action == 'use' and allowed:
        if not item.load_secret_sync(None):
            raise RuntimeError()
        return consume(kind, item.get_secret().get_text(), target)
    return '用途不匹配或仅限本地保管'


if __name__ == '__main__':
    try:
        print(main(*sys.argv[1:]))
    except subprocess.TimeoutExpired:
        print('操作超时，请核对本机状态')
    except Exception:
        print('操作失败，请检查 GNOME 密钥环或网络连接')
