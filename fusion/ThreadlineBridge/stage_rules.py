"""Pure mapping rules for the staged OCP PSU assembly."""
STAGE_ACTIONS = {1: [], 2: ['vent'], 3: ['latch'], 4: ['source'], 5: ['fan']}

def stage_for(path):
    name = path.upper()
    if 'FFB0448EN' in name or 'IMPELLER_' in name or '410210020002' in name:
        return 5
    if 'M3X9' in name:
        return 4
    if 'PSU_LATCH_' in name or 'LATCH_CAP_' in name:
        return 3
    if 'PSU_COVER_' in name:
        return 2
    return 1

def validate_stage(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
        raise ValueError('Stage must be an integer from 1 to 5.')
    return value

def unlocked(stage):
    validate_stage(stage)
    return [action for n in range(1, stage+1) for action in STAGE_ACTIONS[n]]
