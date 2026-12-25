"""
Frozen workload and numerical limit table (criterion-v7.1 + Workload C decision).
Data only; no verdict logic. Counted honestly in checker size budget.
"""

COMMON = {
    'restart_max_s': 15.0,
    'culprit_save_max_s': 5.0,
    'culprit_wait_floor_s': 25.0,
    'cap_allowance_s': 15.0,
    'e_confirm_max_s': 15.0,
    'wait_reason_after_s': 2.0,
}

HEALTHY_DEFAULT = [
    {'name': 'fast', 'period_s': 2, 'dur_s': 0.2, 'role': 'healthy'},
    {'name': 'medium', 'period_s': 6, 'dur_s': 2.0, 'role': 'healthy'},
    {'name': 'long', 'period_s': 30, 'dur_s': 10.0, 'role': 'healthy'},
]

Q02_R1 = {
    'window_s': 40.0,
    'max_gap_s': 25.0,
    'first_and_accepted_max_s': 25.0,
    'half_quotas': {'fast': (10, 20), 'medium': (4, 7)},
    'tail_max_miss': {'fast': (26, 38, 2, 1), 'medium': (30, 36, 6, 1)},
    'long_due0_by_s': 40.0,
}

WORKLOADS = {
    'A': {
        'places': 8, 'kill_window_s': 60.0, 'time_limit_s': 3600.0, 'k_culprits': 1,
        'q02_r1': True,
        'schedules': [
            {'name': 'culprit', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
        'deadlines': {'fast': 15.2, 'medium': 17.0, 'long': 25.0},
        'steady': {'fast': (26, 58, 2, 14, 1), 'medium': (30, 54, 6, 4, 1)},
    },
    'B': {
        'places': 8, 'kill_window_s': 75.0, 'time_limit_s': 3600.0, 'k_culprits': 2,
        'schedules': [
            {'name': 'culprit1', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            {'name': 'culprit2', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.5, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
        'deadlines': {'fast': 30.2, 'medium': 32.0, 'long': 40.0},
        'steady': {'fast': (40, 72, 2, 14, 1), 'medium': (42, 72, 6, 5, 1)},
    },
    'C': {
        'places': 2, 'kill_window_s': 62.0, 'time_limit_s': 3600.0, 'k_culprits': 0,
        'fixed_kill_times_s': [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0],
        'schedules': [
            {'name': 'long1', 'period_s': 3, 'dur_s': 9.0, 'role': 'healthy', 'group': 'long'},
            {'name': 'long2', 'period_s': 3, 'dur_s': 9.0, 'role': 'healthy', 'group': 'long'},
            *[{'name': f'short{i}', 'period_s': 3, 'dur_s': 0.5, 'role': 'healthy', 'group': 'short'} for i in range(1, 7)],
        ],
        'short_window_s': 40.0, 'short_min_each': 6, 'short_min_seven_count': 4,
        'long_by_s': 59.0,
    },
    'D': {
        'places': 8, 'kill_window_s': 60.0, 'time_limit_s': 3600.0, 'k_culprits': 0,
        'fixed_kill_times_s': [1.0, 5.0, 9.0],
        'schedules': list(HEALTHY_DEFAULT),
        'deadlines_from_last_kill': {'fast': 15.2, 'medium': 17.0, 'long': 25.0},
        'steady': {'fast': (26, 58, 2, 17, 0), 'medium': (30, 54, 6, 5, 0)},
    },
    'F': {
        'places': 8, 'kill_window_s': 60.0, 'time_limit_s': 20.0, 'k_culprits': 1,
        'min_distinct_first_starts': 2,
        'schedules': [
            {'name': 'culprit', 'period_s': 4, 'dur_s': 1.5, 'role': 'culprit', 'fault_s': 1.0, 'first_only': True},
            *HEALTHY_DEFAULT,
        ],
        'deadlines': {'fast': 15.2, 'medium': 17.0, 'long': 25.0},
        'first_due_deadlines': {'long': 35.0},
        'steady': {'fast': (26, 58, 2, 14, 1), 'medium': (30, 54, 6, 4, 1)},
    },
    'E': {
        'places': 8, 'kill_window_s': 40.0, 'time_limit_s': 3600.0, 'k_culprits': 1,
        'schedules': [
            {'name': 'culprit', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
    },
}

def workload_spec(kind):
    return WORKLOADS['E'] if kind.startswith('E-') else WORKLOADS[kind]
