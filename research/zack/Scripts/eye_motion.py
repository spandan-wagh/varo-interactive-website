"""Zack, neutral eye study. Authored timings and normalized rig values, sampled at 60 fps."""
from math import atan2, degrees, hypot

RATE = 60
FRAMES = 318

# Start frame, transition length in frames and target relative to the eye midpoint.
# +X runs toward the character's left, +Y is forward and +Z is up. Units are cm.
# The page is below eye height. The viewing camera stands in for a listener.
TARGETS = [
    (0,   0, -5.5, 54.0, -14.7),
    (20,  3, -2.0, 54.0, -14.7),
    (37,  3,  1.0, 54.0, -14.8),
    (59,  3,  5.6, 54.0, -14.8),
    # Land near one eye, then refocus once near the center of the face.
    (78,  5, -2.75, 85.0,  1.38),
    (84, 10, -2.52, 85.0,  1.22),
    (97,  3,  0.58, 85.0,  1.04),
    (101, 9,  0.32, 85.0,  1.10),
    # Smooth sub-degree changes on a shared target, with no frame noise.
    (111,31,  0.10, 85.0,  0.86),
    (143,28, -0.24, 85.0,  1.03),
    (173,19,  0.00, 85.0,  1.10),
    (193, 5,  4.6, 54.0, -14.7),
    (219, 3,  6.8, 54.0, -14.8),
    (236, 4, -6.9, 54.0, -16.3),
    (254, 3, -3.7, 54.0, -16.1),
    (278, 3,  0.1, 54.0, -16.0),
    (300, 4, -5.5, 54.0, -14.7),
]

# Each tuple is (onset, close, hold, open) in frames. One blink across a line return.
BLINKS = [(233, 5.0, 1.1, 9.6)]
HALF_IPD = 3.0144

def ease(t):
    t = min(1., max(0., t))
    return t**3 * (10 + t * (-15 + 6*t))

def fixation(frame):
    old = TARGETS[0][2:]
    for start, length, *target in TARGETS[1:]:
        if frame < start:
            break
        if frame <= start + length:
            w = ease((frame-start)/length)
            return tuple(a + (b-a)*w for a, b in zip(old, target))
        old = target
    return old

def blink(frame, side):
    amount = 0.0
    for start, close, hold, opening in BLINKS:
        t = frame - start - (0.16 if side == "R" else 0.0)
        if 0. <= t < close:
            amount = ease(t/close)
        elif close <= t <= close + hold:
            amount = 1.
        elif close + hold < t < close + hold + opening:
            # The first part of the reopening is quicker than the last part.
            u = (t-close-hold)/opening
            amount = 1.-ease(1. - (1.-u)**1.35)
    return amount

def sample(frame):
    x, y, z = fixation(frame)
    result = {}
    for side, origin in [('L', HALF_IPD), ('R', -HALF_IPD)]:
        yaw = degrees(atan2(x-origin, y))
        pitch = degrees(atan2(z, hypot(x-origin,y)))
        # Shared angular mapping with Zack-specific eye spacing. The face solver couples the lids to vertical gaze.
        # A gentle release after the look up. Let RigLogic handle lid follow.
        settle = .115 * ease((frame-85)/13)
        settle -= .056 * ease((frame-101)/17)
        settle -= .059 * ease((frame-180)/13)
        values = {'Relax': settle,
                  'LookLeft': yaw/42.3, 'LookRight': -yaw/42.3,
                  'LookUp': pitch/40., 'LookDown': -pitch/39.9,
                  'Blink': blink(frame,side)}
        for channel,value in values.items():
            result[channel+side] = min(1.,max(0.,value))
    return result

def curves():
    result = {name: [] for name in sample(0)}
    for i in range(FRAMES+1):
        for name, value in sample(i).items():
            result[name].append((i,value))
    return result
