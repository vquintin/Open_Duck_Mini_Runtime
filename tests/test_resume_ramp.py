import numpy as np
import pytest
from mini_bdx_runtime.resume_ramp import ResumeRamp

DT = 0.02
HELD = np.zeros(14)
POLICY = np.full(14, 0.2)


def test_eases_from_the_held_pose_to_the_policy():
    ramp = ResumeRamp(DT, duration=1.0)
    sent = [HELD]
    for _ in range(50):
        assert ramp.active
        sent.append(ramp.blend(POLICY, sent[-1]))
    assert not ramp.active
    assert sent[-1] == pytest.approx(POLICY)
    # 0.2 rad used to go out in one step.
    assert np.abs(np.diff(sent, axis=0)).max() < 0.01


def test_leaves_the_walk_alone_afterwards():
    ramp = ResumeRamp(DT, duration=0.1)
    for _ in range(5):
        ramp.blend(POLICY, HELD)
    assert ramp.blend(POLICY, HELD) is POLICY


def test_a_pause_in_mid_ramp_starts_again_from_the_new_pose():
    ramp = ResumeRamp(DT, duration=1.0)
    for _ in range(25):
        sent = ramp.blend(POLICY, HELD)
    ramp.reset()
    assert ramp.active
    assert np.abs(ramp.blend(POLICY, sent) - sent).max() < 0.001


def test_the_held_pose_is_not_aliased():
    ramp = ResumeRamp(DT, duration=1.0)
    last = HELD.copy()
    ramp.blend(POLICY, last)
    last[:] = 9.0
    assert np.abs(ramp.blend(POLICY, last)).max() < 0.2
