"""Check scheduling independently of RF sample health. Never touch the SDR."""
from datetime import timedelta
import meteor_pipeline as pipeline

PREFIX = 'rf-watchkeeper-meteor-'
PLAN = PREFIX + 'plan.service'


def planner_state(plan, stamp):
    try:
        if not isinstance(plan['passes'], list):
            return 'missing'
        age = stamp - pipeline.dt(plan['generated_at'])
    except (AttributeError, TypeError, KeyError, ValueError):
        return 'missing'
    if age < timedelta(0) or age > timedelta(hours=8):
        return 'stale'
    return 'overdue' if age >= timedelta(hours=2) else 'current'


def check():
    root = pipeline.ROOT
    if (root / 'data/acquisition-suspended.json').exists() or not pipeline.read(root / 'meteor-config.json')['enabled']:
        return
    pipeline.synchronized()
    stamp = pipeline.now()
    try:
        state = planner_state(pipeline.plans(), stamp)
    except ValueError:
        state = 'missing'
    # Never activate intentionally disabled or masked timers.
    timers = [PREFIX + name + '.timer' for name in ('plan', 'dispatch')]
    actions = [unit for unit in timers if not pipeline.active(unit) and
               pipeline.command(['systemctl', 'show', unit, '-p', 'UnitFileState', '--value']) == 'enabled']
    if state != 'current':
        print('Planner ' + state, flush=True)
        if pipeline.active(timers[0]) and not pipeline.active(PLAN):
            actions.append(PLAN)
    if not actions or pipeline.active(pipeline.CAPTURE_SERVICE):
        return
    with pipeline.lock('schedule'):
        path = pipeline.STATE / 'planner-retries.json'
        attempts = pipeline.read(path) if path.exists() else []
        recent = [t for t in attempts if stamp - pipeline.dt(t) < timedelta(hours=1)]
        if len(recent) >= 2:
            print('Planner recovery budget exhausted')
            return
        pipeline.save(path, recent + [stamp.isoformat()])
    print('Requesting', *actions, flush=True)
    pipeline.command(['systemctl', 'start', '--no-block', *actions])


if __name__ == '__main__':
    try:
        check()
    except BlockingIOError:
        print('Schedule locked, deferring')
