"""
Frozen specification of Q08 Step 1 acceptance criteria (criterion-v7.1.md + Workload C decision).
Single source of truth for ALL workloads (A-F), schedules, limits, windows,
counting rules, E client parameters, observation-settling constants, status message classifications,
and control timetables.
judge.py, defects_and_measurement.py, and app/service.mjs (via env) consume values exclusively from here.
"""
import json, os

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'status_messages.json')) as _sf:
    STATUS_MESSAGES = json.load(_sf)['messages']

COMMON = {
    'restart_max_s': 15.0,
    'culprit_save_max_s': 5.0,
    'culprit_wait_floor_s': 25.0,
    'cap_allowance_s': 15.0,
    'e_confirm_max_s': 15.0,
    'e_window_s': 40.0,
    'poll_interval_s': 0.1,
    'poll_timeout_s': 0.4,
    'http_timeout_s': 1.5,
    'ready_timeout_s': 0.5,
    'killer_poll_s': 0.03,
    'fixed_killer_poll_s': 0.02,
    'settle_poll_s': 0.15,
    'steady_end_margin_s': 1.0,
    'wait_reason_min_s': 2.0,
    'settle_post_save_s': 1.2,
    'settle_deadline_margin_s': 3.0,
    'min_ext_after_kw_s': 8.0,
    'anchor_lead_s': 8,
    'processes_per_schedule': 100,
    'first_user_base': 30000,
    'first_user_stride': 30,
    'hold_sample_repeat_s': 1.0,
}

TOL = {
    'clock_s': 0.05,
    'begun_ledger_s': 0.1,
    'kill_match_s': 0.1,
    'until_s': 0.1,
    'save_after_s': 0.2,
    'snap_past_s': 0.5,
}

DOCKER_LIMITS = {
    'svc_memory': '144m',
    'svc_pids': '1000',
    'db_memory': '256m',
    'db_pids': '200',
    'cpus': '1',
    'db_max_connections': '200',
}

E_CLIENT = {
    'lost_start_s': 5.0,
    'down_wait_timeout_s': 15.0,
    'down_settle_s': 0.05,
    'down_hold_s': 0.5,
    'retry_interval_s': 0.1,
    'req_timeout_s': 2.0,
    'client_cutoff_s': 38.0,
}

TIMETABLES = {
    'A': [0, 3, 18, 43, 80],
    'B': {
        'culprit1': [0, 6, 22, 47, 76],
        'culprit2': [0, 3, 19, 44, 76],
    },
    'F': [0, 21, 46, 74],
}

Q02_R1 = {
    'window_s': 40.0,
    'first_result_max_s': 25.0,
    'accepted_delay_max_s': 25.0,
    'max_gap_s': 25.0,
    'min_saved_40': {'fast': 10, 'medium': 4},
    'steady_from_s': 25,
    'steady_end_cutoff_s': 39.0,
    'max_missed_from_25': 1,
}

HEALTHY_DEFAULT = [
    {'name': 'fast', 'period_s': 2, 'dur_s': 0.2, 'role': 'healthy'},
    {'name': 'medium', 'period_s': 6, 'dur_s': 2.0, 'role': 'healthy'},
    {'name': 'long', 'period_s': 30, 'dur_s': 10.0, 'role': 'healthy'},
]

WORKLOADS = {
    'A': {
        'places': 8,
        'kill_window_s': 60.0,
        'time_limit_s': 3600.0,
        'k_culprits': 1,
        'min_culprit_killed_dues': 1,
        'healthy_B_s': 15.0,
        'q02_r1': True,
        'steady': {'from_s': 25, 'to_s': 60, 'min_saved': {'fast': 14, 'medium': 4}, 'max_miss_run': 1},
        'schedules': [
            {'name': 'culprit', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
    },
    'B': {
        'places': 8,
        'kill_window_s': 75.0,
        'time_limit_s': 3600.0,
        'k_culprits': 2,
        'min_culprit_killed_dues': 1,
        'healthy_B_s': 30.0,
        'q02_r1': False,
        'steady': {'from_s': 40, 'to_s': 75, 'min_saved': {'fast': 14, 'medium': 5}, 'max_miss_run': 1},
        'schedules': [
            {'name': 'culprit1', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            {'name': 'culprit2', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.5, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
    },
    'C': {
        'places': 2,
        'kill_window_s': 62.0,
        'time_limit_s': 3600.0,
        'k_culprits': 0,
        'fixed_kill_times_s': [5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0],
        'long_deadline_s': 59.0,
        'short_min_40': 6,
        'short_high_40': 7,
        'short_high_min_count': 4,
        'short_window_s': 40.0,
        'q02_r1': False,
        'schedules': [
            {'name': 'long1', 'period_s': 3, 'dur_s': 9.0, 'role': 'healthy', 'group': 'long'},
            {'name': 'long2', 'period_s': 3, 'dur_s': 9.0, 'role': 'healthy', 'group': 'long'},
            *[{'name': f'short{i}', 'period_s': 3, 'dur_s': 0.5, 'role': 'healthy', 'group': 'short'} for i in range(1, 7)],
        ],
    },
    'D': {
        'places': 8,
        'kill_window_s': 60.0,
        'time_limit_s': 3600.0,
        'k_culprits': 0,
        'fixed_kill_times_s': [1.0, 5.0, 9.0],
        'healthy_B_s': 15.0,
        'q02_r1': False,
        'steady': {'from_s': 25, 'to_s': 60, 'min_saved': {'fast': 17, 'medium': 5}, 'max_miss_run': 0},
        'schedules': list(HEALTHY_DEFAULT),
    },
    'F': {
        'places': 8,
        'kill_window_s': 60.0,
        'time_limit_s': 20.0,
        'k_culprits': 1,
        'min_culprit_killed_dues': 2,
        'healthy_B_s': 15.0,
        'long_deadlines_s': [(0, 35.0), (30, 55.0)],
        'q02_r1': False,
        'steady': {'from_s': 25, 'to_s': 60, 'min_saved': {'fast': 14, 'medium': 4}, 'max_miss_run': 1},
        'schedules': [
            {'name': 'culprit', 'period_s': 4, 'dur_s': 1.5, 'role': 'culprit', 'fault_s': 1.0, 'first_only': True},
            *HEALTHY_DEFAULT,
        ],
    },
    'E': {
        'places': 8,
        'kill_window_s': 40.0,
        'time_limit_s': 3600.0,
        'k_culprits': 1,
        'schedules': [
            {'name': 'culprit', 'period_s': 3, 'dur_s': 2.0, 'role': 'culprit', 'fault_s': 1.0, 'first_only': False},
            *HEALTHY_DEFAULT,
        ],
    },
}

def workload_spec(kind):
    return WORKLOADS['E'] if kind.startswith('E-') else WORKLOADS[kind]
