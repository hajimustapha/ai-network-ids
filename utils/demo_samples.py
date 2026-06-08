"""
utils/demo_samples.py
Hard-coded NSL-KDD records for live demo / presentation use.
"""

# ── Normal traffic sample ─────────────────────────────────────────────────────
# Taken from the NSL-KDD training set – a typical HTTP connection labelled normal.

NORMAL_SAMPLE = {
    "duration":                  0,
    "protocol_type":             "tcp",
    "service":                   "http",
    "flag":                      "SF",
    "src_bytes":                 232,
    "dst_bytes":                 8153,
    "land":                      0,
    "wrong_fragment":            0,
    "urgent":                    0,
    "hot":                       0,
    "num_failed_logins":         0,
    "logged_in":                 1,
    "num_compromised":           0,
    "root_shell":                0,
    "su_attempted":              0,
    "num_root":                  0,
    "num_file_creations":        0,
    "num_shells":                0,
    "num_access_files":          0,
    "num_outbound_cmds":         0,
    "is_host_login":             0,
    "is_guest_login":            0,
    "count":                     5,
    "srv_count":                 5,
    "serror_rate":               0.0,
    "srv_serror_rate":           0.0,
    "rerror_rate":               0.0,
    "srv_rerror_rate":           0.0,
    "same_srv_rate":             1.0,
    "diff_srv_rate":             0.0,
    "srv_diff_host_rate":        0.0,
    "dst_host_count":            9,
    "dst_host_srv_count":        9,
    "dst_host_same_srv_rate":    1.0,
    "dst_host_diff_srv_rate":    0.0,
    "dst_host_same_src_port_rate": 0.11,
    "dst_host_srv_diff_host_rate": 0.0,
    "dst_host_serror_rate":      0.0,
    "dst_host_srv_serror_rate":  0.0,
    "dst_host_rerror_rate":      0.0,
    "dst_host_srv_rerror_rate":  0.0,
}

# ── Attack traffic sample ─────────────────────────────────────────────────────
# A neptune DoS attack from the NSL-KDD dataset.

ATTACK_SAMPLE = {
    "duration":                  0,
    "protocol_type":             "tcp",
    "service":                   "private",
    "flag":                      "S0",
    "src_bytes":                 0,
    "dst_bytes":                 0,
    "land":                      0,
    "wrong_fragment":            0,
    "urgent":                    0,
    "hot":                       0,
    "num_failed_logins":         0,
    "logged_in":                 0,
    "num_compromised":           0,
    "root_shell":                0,
    "su_attempted":              0,
    "num_root":                  0,
    "num_file_creations":        0,
    "num_shells":                0,
    "num_access_files":          0,
    "num_outbound_cmds":         0,
    "is_host_login":             0,
    "is_guest_login":            0,
    "count":                     511,
    "srv_count":                 511,
    "serror_rate":               1.0,
    "srv_serror_rate":           1.0,
    "rerror_rate":               0.0,
    "srv_rerror_rate":           0.0,
    "same_srv_rate":             1.0,
    "diff_srv_rate":             0.0,
    "srv_diff_host_rate":        0.0,
    "dst_host_count":            255,
    "dst_host_srv_count":        255,
    "dst_host_same_srv_rate":    1.0,
    "dst_host_diff_srv_rate":    0.0,
    "dst_host_same_src_port_rate": 0.0,
    "dst_host_srv_diff_host_rate": 0.0,
    "dst_host_serror_rate":      1.0,
    "dst_host_srv_serror_rate":  1.0,
    "dst_host_rerror_rate":      0.0,
    "dst_host_srv_rerror_rate":  0.0,
}


def get_normal_sample() -> dict:
    return dict(NORMAL_SAMPLE)


def get_attack_sample() -> dict:
    return dict(ATTACK_SAMPLE)
