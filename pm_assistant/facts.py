"""Historical facts. Periods [start, end), timezone required."""
from datetime import datetime


def dt(value):
    value = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if value.tzinfo is None:
        raise ValueError('Timezone required')
    return value


def at_end(issue, end):
    state, labels = issue['state'], set(issue['labels'])
    for e in sorted(issue['events'], key=lambda x: (dt(x['created_at']), x.get('id', 0)), reverse=True):
        if dt(e['created_at']) < end:
            continue
        event = e['event']
        if event == 'closed':
            state = 'open'
        elif event == 'reopened':
            state = 'closed'
        elif event == 'labeled':
            labels.discard((e.get('label') or {}).get('name'))
        elif event == 'unlabeled':
            labels.add((e.get('label') or {}).get('name'))
    flow = [c for c in issue['flow'] if dt(c['created_at']) < end]
    last = max(flow, key=lambda x: (dt(x['created_at']), x['id']))['body'][6:] if flow else None
    blocked = state == 'open' and ('blocked' in {str(x).lower() for x in labels} or last == 'Blocked')
    active = state == 'open' and last in ('In Progress', 'Waiting Review', 'Review', 'Testing')
    return state, blocked, active


def build(snapshot, start, end, scope=None):
    a, b = dt(start), dt(end)
    if a >= b or b > dt(snapshot['collected_at']):
        raise ValueError('Invalid/future interval')
    issues = [x for x in snapshot['issues'] if dt(x['created_at']) < b
              and (scope is None or x['number'] in scope)]
    if scope is not None and {x['number'] for x in issues} != set(scope):
        raise ValueError('Scope contains absent/not-yet-created issues')
    states = {x['number']: at_end(x, b) for x in issues}
    closed_events = [(x['number'], e) for x in issues for e in x['events']
                     if e['event'] == 'closed' and a <= dt(e['created_at']) < b]
    completed = sorted({n for n, _ in closed_events if states[n][0] == 'closed'})
    prs = [p for p in snapshot['pulls'] if dt(p['created_at']) < b]
    merged = [p['number'] for p in prs if p['merged_at'] and a <= dt(p['merged_at']) < b]
    open_prs = [p['number'] for p in prs if not p['closed_at'] or dt(p['closed_at']) >= b]
    deps = [d for d in snapshot['deployments'] if a <= dt(d['created_at']) < b]
    dep_states = []
    for d in deps:
        statuses = [s for s in d['statuses'] if dt(s['created_at']) < b]
        dep_states.append(max(statuses, key=lambda s: (dt(s['created_at']), s['id']))['state'] if statuses else None)
    metrics = {
        'issues_total': len(issues), 'issues_closed_at_end': sum(s[0] == 'closed' for s in states.values()),
        'issues_open_at_end': sum(s[0] == 'open' for s in states.values()),
        'issues_completed_in_period': len(completed),
        'issues_created_in_period': sum(a <= dt(x['created_at']) < b for x in issues),
        'issues_in_progress_confirmed': sum(s[2] for s in states.values()),
        'issues_blocked_confirmed': sum(s[1] for s in states.values()),
        'flow_status_coverage_complete': all(any(dt(c['created_at']) < b for c in x['flow'])
                                          for x in issues if states[x['number']][0] == 'open'),
        'prs_merged_repository': len(merged), 'prs_open_repository_at_end': len(open_prs),
        'deployments_created_repository': len(deps) if snapshot['availability']['deployments'] else None,
        'deployments_success_at_end': dep_states.count('success') if snapshot['availability']['deployments'] else None,
        'delay_causes': None, 'delivery_forecast': None,
    }
    return {'repository': snapshot['repository'], 'start': start, 'end_exclusive': end,
            'scope': scope, 'metrics': metrics, 'completed': completed,
            'issue_states': {str(n): {'state': s[0], 'blocked': s[1], 'in_progress': s[2]} for n, s in states.items()},
            'merged_prs_repository': sorted(merged), 'open_prs_repository': sorted(open_prs),
            'sources': [x['html_url'] for x in issues] + [p['html_url'] for p in prs if p['number'] in merged],
            'warnings': snapshot['warnings'],
            'limitations': ['PR и deployments посчитаны по репозиторию; задачи — по выбранному scope.',
                           'Закрытие Issue не подтверждает независимый DoD/UAT.',
                           'Отсутствие blocked/FLOW не доказывает отсутствие блокеров.',
                           'Удалённые Issues и удалённые/изменённые комментарии недоступны; Projects не реконструируется.']}


LABELS = {
    'issues_total': 'Задач в выбранном объёме',
    'issues_closed_at_end': 'Закрытых задач на конец периода',
    'issues_open_at_end': 'Открытых задач на конец периода',
    'issues_completed_in_period': 'Задач закрыто за период и остаётся закрыто на его конец',
    'issues_created_in_period': 'Задач создано за период',
    'issues_in_progress_confirmed': 'Задач в работе с подтверждением FLOW',
    'issues_blocked_confirmed': 'Задач с подтверждённым признаком блокировки',
    'flow_status_coverage_complete': 'Полнота FLOW для открытых задач',
    'prs_merged_repository': 'PR объединено за период по репозиторию',
    'prs_open_repository_at_end': 'Открытых PR на конец периода по репозиторию',
    'deployments_created_repository': 'Deployment-записей создано за период',
    'deployments_success_at_end': 'Из них с последним статусом success на конец периода',
    'delay_causes': 'Причины задержек', 'delivery_forecast': 'Прогноз сроков',
}


def claims(facts):
    result = []
    for key, label in LABELS.items():
        value = facts['metrics'][key]
        display = 'нет данных' if value is None else ('да' if value else 'нет') if isinstance(value, bool) else str(value)
        result.append({'id': key, 'value': value,
                       'options': [f'{label}: {display}.', f'{label} — {display}.'],
                       'source': f'facts.json#/metrics/{key}'})
    return result
