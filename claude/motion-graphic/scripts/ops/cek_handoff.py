"""Build an exact, reviewed scene packet. Source spans are UTF-8 byte offsets."""
from hashlib import sha256
import json


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    return sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def packet(source, plan, target, *, elsewhere=None):
    raw = source.encode()
    require(raw and sha256(raw).hexdigest() == plan['source_hash'], 'stale message')
    tasks = plan['tasks']
    require(target in tasks and all(tasks), 'unknown task')
    selections = {key: [] for key in tasks}
    cursor = 0
    for span in plan.get('spans', [{'end': len(raw), 'to': '*'}]):
        end, to = span['end'], span['to']
        require(type(end) is int and cursor < end <= len(raw), 'range')
        excerpt = raw[cursor:end].decode()
        if to == '*':
            to = list(tasks)
        require(isinstance(to, list) and set(to) <= tasks.keys(), 'unknown recipient')
        require(to, 'unassigned source: use * for shared limits or omit spans for intact delivery')
        if elsewhere is not None and target not in to:
            elsewhere.append(dict(start=cursor, end=end, text=excerpt, to=to))
        for key in set(to):
            selections[key].append(dict(start=cursor, end=end, text=excerpt))
        cursor = end
    require(cursor == len(raw) and all(selections.values()), 'incomplete coverage')
    task = tasks[target]
    for key in ('context', 'strategy', 'preserve', 'expected', 'risk', 'decision'):
        require(isinstance(task.get(key), str) and task[key].strip(), key)
    require(plan['shared'].strip() and not task.get('conflict'), 'missing context or conflict')
    return dict(shared=plan['shared'], local=task['context'], original=selections[target],
                head={k:v for k,v in task.items() if k != 'context'}, scene=target,
                source_hash=plan['source_hash'], basis=plan['basis'])
