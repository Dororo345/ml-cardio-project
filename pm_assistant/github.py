"""Read-only GitHub REST client; bounded retries and same-origin pagination."""
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class APIError(RuntimeError):
    pass


class GitHub:
    def __init__(self, repo, token=None, opener=urlopen, sleep=time.sleep):
        if not re.fullmatch(r'[\w.-]+/[\w.-]+', repo):
            raise ValueError('repo must be owner/name')
        self.base = f'https://api.github.com/repos/{repo}/'
        self.token = token if token is not None else os.getenv('GH_TOKEN', '')
        self.opener, self.sleep, self.calls = opener, sleep, 0

    def get(self, url):
        if not url.startswith(self.base) or urlparse(url).netloc != 'api.github.com':
            raise APIError('Unsafe pagination origin/path')
        headers = {'Accept': 'application/vnd.github+json',
                   'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'Cardio-PM-LZ13'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        for attempt in range(4):
            try:
                self.calls += 1
                print(f'GitHub GET {self.calls}: {url}', flush=True)
                with self.opener(Request(url, headers=headers), timeout=45) as response:
                    return json.load(response), response.headers
            except HTTPError as exc:
                retry = exc.code in (429, 500, 502, 503, 504) or (
                    exc.code == 403 and (exc.headers.get('X-RateLimit-Remaining') == '0'
                                         or exc.headers.get('Retry-After')))
                if not retry or attempt == 3:
                    raise APIError(f'GitHub HTTP {exc.code}: access/resource/rate limit; {url}') from None
                delay, reset = exc.headers.get('Retry-After'), exc.headers.get('X-RateLimit-Reset')
                try:
                    delay = float(delay) if delay else max(1, float(reset) - time.time()) if reset else 2 ** attempt
                except ValueError:
                    delay = 2 ** attempt
                if delay > 60:
                    raise APIError('GitHub rate limit: retry after reset (>60s)') from None
                self.sleep(max(1, delay))
            except (URLError, TimeoutError, OSError):
                if attempt == 3:
                    raise APIError(f'GitHub transport unavailable: {url}') from None
                self.sleep(2 ** attempt)
            except (ValueError, TypeError):
                raise APIError(f'GitHub invalid JSON: {url}') from None

    def pages(self, path):
        url = self.base + path + ('&' if '?' in path else '?') + 'per_page=100'
        result, seen = [], set()
        while url:
            if url in seen:
                raise APIError('Pagination loop')
            seen.add(url)
            data, headers = self.get(url)
            if not isinstance(data, list):
                raise APIError('Expected GitHub array')
            result.extend(data)
            match = re.search(r'<([^>]+)>;\s*rel="next"', headers.get('Link', ''))
            url = match.group(1) if match else None
        return result


def collect(client):
    """Persist technical fields only. Bodies, identities, arbitrary comments excluded."""
    snapshot = {'repository': client.base.rstrip('/').split('/repos/')[1],
                'collected_at': datetime.now(timezone.utc).isoformat(),
                'issues': [], 'pulls': [], 'deployments': [], 'availability': {}, 'warnings': []}
    def issue_data(item):
        if 'pull_request' in item:
            return None
        issue = {k: item.get(k) for k in ('number', 'created_at', 'closed_at', 'state', 'html_url')}
        issue['labels'] = [x['name'] for x in item.get('labels', [])]
        n = item['number']
        issue['events'] = [{k: e.get(k) for k in ('id', 'event', 'created_at', 'label')}
                           for e in client.pages(f'issues/{n}/events')
                           if e.get('event') in ('closed', 'reopened', 'labeled', 'unlabeled')]
        issue['flow'] = [{'id': c['id'], 'created_at': c['created_at'],
                          'html_url': c['html_url'], 'body': c['body'].strip()}
                         for c in client.pages(f'issues/{n}/comments')
                         if re.fullmatch(r'FLOW: (Ready|In Progress|Waiting Review|Review|Testing|Blocked)',
                                         c.get('body', '').strip())
                         and c.get('updated_at') == c.get('created_at')]
        return issue
    with ThreadPoolExecutor(max_workers=4) as pool:
        snapshot['issues'] = [x for x in pool.map(issue_data, client.pages('issues?state=all')) if x is not None]
    snapshot['pulls'] = [{k: p.get(k) for k in ('number', 'html_url', 'created_at', 'closed_at', 'merged_at')}
                         for p in client.pages('pulls?state=all')]
    try:
        def deployment_data(d):
            return {
                **{k: d.get(k) for k in ('id', 'created_at', 'environment', 'url')},
                'statuses': [{k: s.get(k) for k in ('id', 'state', 'created_at', 'url')}
                             for s in client.pages(f'deployments/{d["id"]}/statuses')]}
        with ThreadPoolExecutor(max_workers=4) as pool:
            snapshot['deployments'] = list(pool.map(deployment_data, client.pages('deployments')))
        snapshot['availability']['deployments'] = True
    except APIError as exc:
        snapshot['deployments'] = []
        snapshot['availability']['deployments'] = False
        snapshot['warnings'].append(str(exc))
    snapshot['collected_at'] = datetime.now(timezone.utc).isoformat()
    snapshot['api_requests'] = client.calls
    return snapshot
