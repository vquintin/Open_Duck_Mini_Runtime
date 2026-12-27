"""Eases the servo targets from the held pose to the policy's when the walk
leaves the pause.

The first resume after a start sent the policy's targets at once, 0.16 to
0.20 rad from the standing pose, on all 14 servos. On two 18350 cells bdxv2's
servos went silent there three times running (2026-12-26). Later resumes jump
less (0.03 rad), but a pushed stick started the walk with them: the Pi lost
power 0.7 s after one, as the first walk command came.

The stiffness is left alone: the paused servos already hold the duck up at the
walk's gains, and lowering them would let it sag.
"""

import numpy as np

# How long the targets take to go from the held pose to the policy's; the walk
# command stays at zero meanwhile.
RESUME_RAMP_S = 1.0


class ResumeRamp:
    def __init__(self, dt: float, duration: float = RESUME_RAMP_S) -> None:
        self.steps = max(1, round(duration / dt))
        self.step = 0
        self.held: np.ndarray | None = None

    def reset(self) -> None:
        """Start over at the next blend(): call it while paused."""
        self.step = 0
        self.held = None

    @property
    def active(self) -> bool:
        return self.step < self.steps

    def blend(self, targets: np.ndarray, last_sent: np.ndarray) -> np.ndarray:
        """The targets to send, last_sent being the pose the servos hold."""
        if not self.active:
            return targets
        if self.held is None:
            self.held = last_sent.copy()
        self.step += 1
        s = self.step / self.steps
        s = s * s * (3 - 2 * s)  # smoothstep: ease in and out
        return self.held + s * (targets - self.held)
