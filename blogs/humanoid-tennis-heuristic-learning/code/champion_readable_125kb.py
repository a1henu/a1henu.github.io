"""Analytical G1 tennis controller with floating-base inverse dynamics at 50 Hz."""

from math import sin, cos, pi, atan2

import numpy as np

# Reference axes and array dimensions.
ZERO, UNIT, DOUBLE, TRIPLE, FOUR, EIGHT = 0, 1, 2, 3, 4, 8
DIM, PLANAR = TRIPLE, DOUBLE
IX, IY, IZ = range(DIM)
FIRST, LAST, ROWS, COLS = ZERO, -UNIT, ZERO, UNIT
REST, FULL = float(ZERO), float(UNIT)
HALF, SQUARE = 0.5, DOUBLE
QUARTER = HALF * HALF
TAU, NO_PAD = DOUBLE * np.pi, (ZERO, ZERO)


# Floating-base model: two 6-axis legs, 3-axis torso and two arms.
leg_axes = [IY, IX, IZ, IY, IY, IX]
MIRROR_ARM = np.array([UNIT, -UNIT, -UNIT, UNIT, -UNIT, UNIT, -UNIT])
NFEET, NLEG, NTORSO, NARM = DOUBLE, len(leg_axes), DIM, len(MIRROR_ARM)
BASE = WRENCH = DOUBLE * DIM
WAIST = NFEET * NLEG
LARM = WAIST + NTORSO
RARM = LARM + NARM
NJOINT = RARM + NARM
UPPER, NV = BASE + WAIST, BASE + NJOINT
YAW, ROLL, PITCH = range(NTORSO)
HIP_PITCH, HIP_ROLL, HIP_YAW, KNEE, ANKLE_PITCH, ANKLE_ROLL = range(NLEG)
LEFT, RIGHT = UNIT, -UNIT
ELBOW, WRIST_PITCH = NTORSO + DIM, NTORSO + NARM - DOUBLE
SHOULDER_END = NTORSO + PLANAR
TORSO_SPEED, TORSO_DECEL = TRIPLE, 49
JOINT_MARGIN = 0.18
BALL_RADIUS = 0.0335

# Physical parameters and control timing.
DT = 0.02
HALF_DT = DT * HALF
GRAVITY = 9.81
HIP_TILT = 0.1749
CUBIC_GAIN, REFERENCE_ACCEL = TRIPLE * DOUBLE, FOUR
SOLVE_STEPS, MIN_SAMPLES = TRIPLE, DOUBLE


# The post-bounce and swing timers also set the torso anticipation window.
SWING_WINDOW, POST_BOUNCE, SWING_BUFFER = 0.48, 0.16, 0.05
ARM_KD, HIP_DAMPING, LEG_KD = 44, 0.006, 30
OBSERVER_GAIN = 0.65
DRAG_RANGE = (0.01, 0.04)
VELOCITY_COST = 0.09
SHOULDER_OFFSET, COIL_ANGLE, BACKHAND_TWIST = 0.038, 0.8, 0.1

MM, CM, DM = 0.001, 0.01, 0.1
REBOUND_WINDOW, COMMIT_TIME = 0.55, 0.15
STRIKE_OFFSET, EARLY_CONTACT = 0.8, 1.05
FACE_BIAS = 0.003
REACH_SLOPE, READY_REACH, EXTENSION_GAIN = 6.0, 0.8, 5


def pair(value):
    return value, value


def bounded(x, limit):
    return np.clip(x, -limit, limit)


def axial(xy, z):
    return np.array([xy, xy, z])


FACTORIAL_3 = CUBIC_GAIN
SHOULDER_PITCH_COS, SHOULDER_PITCH_SIN = 0.961245, 0.275692
SHOULDER_ROLL_COS, SHOULDER_ROLL_SIN = 0.961262, 0.275637
SOLVER_EPS, TIME_EPS = 1e-5, 1e-6
ARM = np.r_[WAIST:LARM, RARM:NJOINT]
ORIGIN = np.zeros(DIM)
_LINKS = np.array([
    ORIGIN, [-0.0039635, ZERO, 0.044], ORIGIN, [0.0039563, -0.10021, 0.24778],
    [ZERO, -SHOULDER_OFFSET, -0.013831], [ZERO, -0.00624, -0.1032],
    [0.015783, ZERO, -0.080518], [DM, -0.00188791, -CM], [SHOULDER_OFFSET, ZERO, ZERO], [0.046, ZERO, ZERO],
])
_SHOULDER = np.array(
    [
        [[UNIT, -0.0002, ZERO], [0.000192, SHOULDER_PITCH_COS, SHOULDER_PITCH_SIN], [-0.000055, -SHOULDER_PITCH_SIN, SHOULDER_PITCH_COS]],
        [[UNIT, ZERO, ZERO], [ZERO, SHOULDER_ROLL_COS, -SHOULDER_ROLL_SIN], [ZERO, SHOULDER_ROLL_SIN, SHOULDER_ROLL_COS]],
    ]
)
_AXES = np.array([IZ, IX, IY, IY, IX, IZ, IY, IX, IY, IZ])
_AX = np.eye(DIM)[_AXES]
_AX_DOT, _AX_CROSS = _AX[:, :, None] * _AX[:, None, :], np.cross(np.eye(DIM), _AX[:, None, :])


def chain(q):
    # Torso and right arm in pelvis coordinates. The link axes are the Jacobian axes.
    c = np.cos(q)[:, None, None]
    r = c * np.eye(DIM) + (UNIT - c) * _AX_DOT + np.sin(q)[:, None, None] * _AX_CROSS
    r[NTORSO:SHOULDER_END] = _SHOULDER @ r[NTORSO:SHOULDER_END]
    for i in range(UNIT, len(q)):
        r[i] = r[i - UNIT] @ r[i]
    pivots = np.vstack((ORIGIN, np.einsum("ijk,ik->ij", r[:LAST], _LINKS[UNIT:]).cumsum(axis=ROWS)))
    axes = r[np.arange(len(q)), :, _AXES]
    return pivots, r, axes


def racket(q, tip):
    pivots, r, axes = chain(q)
    p, n = pivots[LAST] + r[LAST] @ tip, r[LAST, :, IY]
    return p, n, np.cross(axes, p - pivots).T, np.cross(axes, n).T


class Arm:
    """Plan the torso and hitting arm together in the moving pelvis frame."""

    bend_limit = .308
    dip = REST
    carry, finish_time = .73, .080

    def __init__(self, info):
        self.rest, self.lo, self.hi = [np.asarray(info[key])[ARM] for key in ("default_joint_qpos", "joint_low", "joint_high")]
        self.tip = np.asarray(info["racket_center_in_right_wrist"])
        self.lo += JOINT_MARGIN
        self.hi -= JOINT_MARGIN
        self.hi[NTORSO + ROLL], self.hi[WRIST_PITCH] = -BACKHAND_TWIST, 1.28
        self.hi[:NTORSO] = [2.35, *pair(self.bend_limit)]
        self.q, self.dq = self.rest.copy(), np.zeros_like(self.rest)
        self.side = None
        self.rest[YAW], self.rest[NTORSO], self.rest[ELBOW] = 0.73, -HALF * COIL_ANGLE, 1.1

    def reference(self, base_pos, base_vel, t, point, normal, velocity):
        # Track the arm reference independently from the noisy position sensors.
        q, v = self.q, self.dq
        self.dip *= .85
        if self.side and -self.finish_time < t <= -.006 and self.carry > ZERO:
            # Carry the wrist through and across the body after contact.
            _, _, J, _ = racket(q, self.tip)
            drift = base_vel + J @ v
            exit_speed = np.array([7.2, self.side * 4.9, 4.2])
            mobility = np.array([.23, .02, .02, .86, .85, UNIT, .77, UNIT, .52, .46])
            T = mobility[:, None] * J.T
            impulse = T @ np.linalg.solve(J @ T + .044 * I, exit_speed - drift)
            a = (self.rest - q) * 39 - 11 * v
            a += self.through * self.carry * (38 * impulse - a)
        elif point is None or t < -.007:
            self.side = None
            a = 39 * (self.rest - q) - 11 * v
            a[YAW] = 23 * (self.rest[YAW] - q[YAW]) - EIGHT * v[YAW]
        else:
            # Absolute trunk tracking compensates for yaw of the pelvis.
            if self.side is None:
                self.side = self.side_request
                self.prior = np.array(
                    [-0.17, *pair(0.12), -HALF, -0.65, -0.6, 1.2, COIL_ANGLE, UNIT - QUARTER, -0.28]
                    if self.side > ZERO
                    else [1.65, ZERO, 0.11, -COIL_ANGLE, -0.2, BACKHAND_TWIST, 1.26, -0.15, COIL_ANGLE, BACKHAND_TWIST]
                )
                self.q_hit = self.prior
            dt = np.clip(t, ZERO, 0.22)
            p, n = point - base_pos - base_vel * dt, normal - [ZERO, 0.01 * self.side, 0.007]
            self.through = self.ease
            u = velocity - self.ease * base_vel
            # Back off an unreachable attempt, avoid swinging into a joint stop.
            p = (UNIT - self.ease) * np.array([0.17, -self.side * READY_REACH, 0.09]) + self.ease * p
            early = np.clip((t - COMMIT_TIME) * FOUR, ZERO, UNIT)
            p[IX] = (UNIT - early) * np.clip(p[IX], -.238, .49) + early * (0.18 if self.side > ZERO else 0.29)
            p[IY] = -self.side * np.clip(-p[IY] * self.side, 0.32, 0.99 if self.side > ZERO else 0.96)
            p[IZ] = np.clip(p[IZ], -self.reach_down, 0.32)
            p[IY] -= self.side * .084 * self.extension
            if self.lunge is not None:
                p[IX] += self.lunge[IX]
                p[IY] -= self.lunge[IY]
                p[IZ] += self.lunge[IZ]
                u *= FULL + self.lunge[DIM]
            target = self.q_hit
            W = np.array([0.095, *pair(0.37), UNIT, HALF, *np.ones(NARM - PLANAR)])
            prior = self.prior.copy()
            extension = np.clip((-self.side * p[IY] - 0.71) * EXTENSION_GAIN, ZERO, UNIT)
            if t > DOUBLE * POST_BOUNCE:
                prior[YAW] += extension * ((-0.31 if self.side > ZERO else 2.03) - prior[YAW])
            else:
                prior[YAW] = target[YAW]
                W[YAW] *= 0.23
            prior[NTORSO:SHOULDER_END] += extension * (np.array([-1.18, -1.14]) - prior[NTORSO:SHOULDER_END])
            prior[WRIST_PITCH] += extension * (HALF * COIL_ANGLE)
            O, reg = axial(.58, .87), (0.016 / W) ** SQUARE

            # Restrict late changes in trunk lean to achievable angular displacements.
            lower, upper = self.lo.copy(), self.hi.copy()
            # A low, oblique backhand needs early trunk range to keep
            # the wrist above the thigh and the tip inside the reach sphere.
            low_reach = REST
            if self.side < REST and p[IZ] < -.104 and t < 0.37:
                radius = np.sqrt(p[IY]**SQUARE + (p[IZ] - .21)**SQUARE + (p[IX] - .13)**SQUARE)
                low_reach = np.clip((radius - 0.775) * 6.7, REST, FULL)
                stretch = np.clip((p[IY] - 0.704) * 9.0, REST, FULL)
                drop = np.clip((-0.313 - p[IZ]) * 19.0, REST, FULL)
                low_reach *= max(stretch, drop)
                low_reach *= np.clip((-.128 - p[IZ]) * 9, REST, FULL)
                low_reach *= np.clip((0.37 - t) * 14.0, REST, FULL)
                self.dip = max(self.dip, 0.68 * low_reach)
                upper[YAW] += 0.27 * low_reach
                upper[WRIST_PITCH] += 0.065 * low_reach
                p += low_reach * np.array([0.015, 0.019, -0.032])
                u *= FULL + 0.1 * low_reach
                n[IZ] += 0.016 * low_reach
            # Keep pitch torque in reserve when braking from a moving backhand.
            load = self.running_backhand * np.clip((t - .085) * 7, REST, FULL) * np.clip((0.92 - t) * 6, REST, FULL)
            load *= FULL - 0.67 * low_reach
            upper[ROLL] -= 0.082 * load
            upper[PITCH] -= 0.2 * load
            # Stretch through a low forehand while keeping a braking margin.
            if self.side > ZERO:
                shallow = np.clip((-p[IZ] - 0.178) * 9, REST, FULL)
                radius = p[IY]**SQUARE + (p[IZ] - .23)**SQUARE
                sweep = np.clip((radius - 0.897) * 6, REST, FULL)
                self.dip = shallow * sweep * np.clip((0.36 - t) * 7, REST, FULL)
                if self.lunge is not None:
                    self.dip = max(self.dip, self.lunge[FOUR])
                # Add drive to an oblique, fully extended low forehand.
                if t < .16 and radius > 1.12 and p[IZ] < -.26 and self.ease > .85 and n[IY] > .18:
                    u *= 1.18
            elif p[IX] < 0.15 and p[IZ] < -0.322:
                self.dip = np.clip((-0.322 - p[IZ]) * 9, REST, 0.97) * np.clip((0.34 - t) * 8, REST, FULL)
            self.through *= FULL - 0.7 * self.dip
            upper[ROLL] += 0.14 * self.dip
            upper[PITCH] += 0.11 * self.dip
            if self.extension > REST:
                upper[ROLL] += self.extension * (0.523 - upper[ROLL])
                upper[PITCH] += self.extension * (0.523 - upper[PITCH])
                upper[WRIST_PITCH] = max(upper[WRIST_PITCH], 1.28 + 0.17 * self.extension)
            # Carry the grip ahead of the hip on a compact high backhand.
            if self.side < REST and velocity[IX] > 5.36 and p[IZ] > 0.082 and t > 0.18 and p[IY] < 0.56:
                upper[NTORSO] = -0.12
                lower[WRIST_PITCH] = -0.04
                upper[NTORSO + ROLL] = -0.28
            if t < .33:
                predicted = q[:NTORSO] + max(REST, t) * v[:NTORSO]
                margin = .003 + 6.6 * max(REST, t)**SQUARE
                idx = slice(YAW, NTORSO)
                predicted = np.clip(predicted, lower[:NTORSO], upper[:NTORSO])
                lower[idx] = np.maximum(lower[idx], predicted[idx] - margin)
                upper[idx] = np.minimum(upper[idx], predicted[idx] + margin)
                target = np.clip(target, lower, upper)
            # Gauss-Newton position and face-normal IK with soft joint limits.
            for _ in range(SOLVE_STEPS):
                r, d, j, h = racket(target, self.tip)
                A = np.vstack([j, O[:, None] * h])
                error = np.concatenate([p - r, O * (self.side * n - d)])
                penalty = target - np.clip(target, lower, upper)
                step = np.linalg.solve(
                    A.T @ A + np.diag(reg + 0.002 + 2.0 * (penalty != ZERO)),
                    A.T @ error - reg * (target - prior) - 2.0 * penalty,
                )
                target = target + step * min(UNIT, 0.28 / (SOLVER_EPS + np.linalg.norm(step)))
            self.q_hit = target
            W[:SHOULDER_END] = [HALF * VELOCITY_COST, *pair(VELOCITY_COST), 0.52, 0.48]
            W[WRIST_PITCH] = 0.65
            M = 0.17 * I + np.outer(n, n)
            # Damped velocity IK prioritizes the normal component of the hit.
            drive = .56 * self.side * self.ease
            bias = np.zeros_like(q)
            bias[YAW] = drive * (VELOCITY_COST / W[YAW])**SQUARE
            vf = np.linalg.solve(
                j.T @ M @ j + 0.003 * h.T @ h + 0.05 * np.outer(h[IZ], h[IZ])
                + np.diag((VELOCITY_COST / W) ** SQUARE),
                j.T @ M @ u + bias,
            )
            vf *= 1.08 * min(1.15, 10 / (np.max(abs(vf)) + SOLVER_EPS), (u @ n) / max(0.1, n @ j @ vf))
            # Aim for a precise wrist position and speed at the intercept.
            h = np.clip(t, 0.082 - 0.015 * low_reach, SWING_WINDOW)
            if t > SWING_WINDOW:
                target = target - vf * 0.045
                vf *= ZERO
            s = min(t, h)
            a = CUBIC_GAIN * (target - q - v * s) / h**SQUARE + (REFERENCE_ACCEL - CUBIC_GAIN * s / h) * (vf - v) / h
            # Drive the torso through the ball after the initial backswing.
            rapid = self.side < REST
            gain = .137 if rapid else SWING_BUFFER
            h = np.clip(t - gain, 0.155, 0.86)
            a[YAW] = (
                CUBIC_GAIN * (target[YAW] - q[YAW]) / h**SQUARE
                - (REFERENCE_ACCEL * v[YAW] + DOUBLE * drive) / h
                + 12 * drive * np.clip((.22 - t) * 7, ZERO, UNIT)
            )
        # Keep the right elbow clear of the torso in the backhand preparation.
        if self.side == -UNIT and point is not None and t > REST:
            joint = NTORSO + ROLL
            clearance = -0.045
            if point[IZ] < base_pos[IZ] - .13:
                if p[IY] < .72 and n[IY] + n[IZ] < -.16 and t < .55:
                    clearance = -.20
                ceiling = np.sqrt(132 * max(REST, clearance - q[joint]))
                a[joint] = min(a[joint], (ceiling - v[joint]) / DT)
        a = bounded(a, 90)
        a[:NTORSO] = bounded(a[:NTORSO], 18)
        # Pre-rotate from the uncoiled split step on a fast backhand.
        fast = self.side == -UNIT and point is not None and t > .14
        pace = 4.8 if fast else TORSO_SPEED
        a[YAW] = bounded(a[YAW], 18. if fast else 14.)
        a[YAW] = np.clip(a[YAW], -TORSO_DECEL * (pace + v[YAW]), TORSO_DECEL * (pace - v[YAW]))
        for idx in (ROLL, PITCH):
            tilt_max = self.bend_limit + self.dip * (0.14 if idx == ROLL else 0.11)
            tilt_max += self.extension * (0.523 - tilt_max)
            vmax = np.sqrt(40 * max(REST, tilt_max - q[idx]))
            vmin = -np.sqrt(40 * max(REST, self.bend_limit + q[idx]))
            a[idx] = bounded(np.clip(v[idx] + DT * a[idx], vmin, vmax) - v[idx], HALF) / DT
        self.q, self.dq = q + DT * v + HALF_DT * DT * a, v + DT * a

        return q, v, a


def rot(ax, q):
    c = np.cos(q)[..., None, None]
    return c * I + (UNIT - c) * ax[..., None] * ax[..., None, :] + np.sin(q)[..., None, None] * np.cross(I, ax[..., None, :])


def quat(q):
    w, *v = q
    return (DOUBLE * w * w - UNIT) * I + DOUBLE * np.outer(v, v) + DOUBLE * w * np.cross(I, v)


I = np.eye(DIM)
X, Y, Z = I
foot_sign = np.array([LEFT, RIGHT])
legs = np.array([
    [ZERO, 0.064452, -0.1027], [ZERO, 0.052, -0.030465], [0.025001, ZERO, -0.12412],
    [-0.078273, 0.0021489, -0.17734], [ZERO, -9.4445e-5, -0.30001],
    [ZERO, ZERO, -0.017558],
])
tilt, reflect = rot(Y, np.array([-HIP_TILT, HIP_TILT])), I - DOUBLE * np.outer(Y, Y)

# Body data in link coordinates. The tensor about each centre stays fixed
# when the translational masses or the attachment offsets are changed.
leg_com = np.array([
    [.00274, .04779, -.02606], [.02981, -.00104, -.08793], [-.05771, -.01098, -.15078],
    [.00546, .00396, -.12074], [-.00727, ZERO, .01114], [.02651, ZERO, -.01642]])
arm_com = np.array([
    [0., -.03589, -.01163], [-.00023, -.00727, -.06324], [.01077, .00295, -.07201],
    [.06496, -.00445, -.01006], [.01714, -.00054, ZERO], [.023, .00112, -.00112],
    [.07459, -.00262, .14766]])
com_offsets = np.vstack((-.07605 * Z, leg_com, leg_com @ reflect,
                         [.00349, .00023, .01803], ORIGIN, [.00203, .00034, .18457],
                         arm_com @ reflect, arm_com))
com_offsets[RARM] = [.07082, .00019, .00162]
leg_masses = [1.35, 1.52, 1.702, 1.932, .074, .608]
arm_masses = [.718, .643, .734, .600, .085445, .48405, .700219]
mass = np.array([3.813, *leg_masses, *leg_masses, .214, .086, 7.818,
                 *arm_masses[:LAST], .8, *arm_masses])


def tensor(rows):
    elements = np.array(rows) * 1e-6
    out = np.empty((len(rows), DIM, DIM))
    i, j = np.triu_indices(DIM)
    out[:, i, j] = out[:, j, i] = elements
    return out


leg_inertias = tensor([
    [1811, 37, -34, 1419, 171, 1281], [2377, -4, -391, 2412, 18, 1660],
    [5777, -541, -2395, 7612, -707, 3149], [11329, 48, -45, 11277, -715, 1517],
    [8, 0, -3, 19, 0, 13], [223, 0, 89, 1616, 0, 1667]])
arm_inertias = tensor([
    [429, 9, 6, 453, -23, 423], [618, 1, 9, 691, 5, 389],
    [999, -8, 141, 1060, 29, 435], [289, -65, 17, 415, 6, 420],
    [48, 4, 0, 37, 0, 55], [166, 12, 12, 430, -1, 430]])
inertia = np.vstack((
    tensor([[10549, 0, 2, 9309, 0, 7918]]), leg_inertias, reflect @ leg_inertias @ reflect,
    tensor([[107, 3, -8, 104, 0, 163], [7, 0, 0, 6, 0, 8], [121698, 31, -3742, 109825, -16, 27522]]),
    reflect @ arm_inertias @ reflect, tensor([[150, 38, -3, 643, 4, 560]]),
    arm_inertias, tensor([[27956, 0, 0, 30104, 0, 2283]])))
leg_armature = [.01018, .0251] * DOUBLE + [.00722] * DOUBLE
armature = 1.025 * np.array([*leg_armature, *leg_armature, leg_armature[0], *leg_armature[-DOUBLE:],
                             *(([.00361] * 5 + [.00425] * DOUBLE) * DOUBLE)])
tree = np.tri(len(mass), len(mass))[:, UNIT:]
tree[NLEG + UNIT:, :NLEG] = ZERO
tree[WAIST + UNIT:, NLEG:WAIST] = ZERO
tree[RARM + UNIT:, LARM:RARM] = ZERO
feet = np.array([NLEG, WAIST])


def kin(q, R):
    # World-aligned positions relative to the pelvis, link rotations and joint axes.
    r = rot(np.tile(I[leg_axes], (NFEET, UNIT)), q[:WAIST]).reshape(NFEET, NLEG, DIM, DIM)
    r[:, [HIP_ROLL, KNEE]] = tilt @ r[:, [HIP_ROLL, KNEE]]
    for i in range(UNIT, NLEG):
        r[:, i] = r[:, i - UNIT] @ r[:, i]
    j = np.stack((legs, legs @ reflect))
    j[:, UNIT:] = np.einsum("...ij,...j->...i", r[:, :LAST], j[:, UNIT:])
    a = r[:, np.arange(NLEG), :, leg_axes].swapaxes(ROWS, COLS)
    pr, rr, ar = chain(q[ARM])
    pl, rl, al = chain(q[WAIST:RARM] * np.r_[np.ones(NTORSO), MIRROR_ARM])
    # Reflect only the arm in the frame of the rotated torso.
    T = rr[PITCH] @ reflect @ rr[PITCH].T
    leg_points = j.cumsum(axis=COLS).reshape(LAST, DIM)
    left_points = (pl[NTORSO:] - pl[PITCH]) @ T + pl[PITCH]
    positions = np.vstack((ORIGIN, leg_points, pr[:NTORSO], left_points, pr[NTORSO:]))
    rotations = np.concatenate((I[None], r.reshape(LAST, DIM, DIM), rr[:NTORSO], T @ rl[NTORSO:] @ reflect, rr[NTORSO:]))
    axes = np.vstack((a.reshape(LAST, DIM), ar[:NTORSO], al[NTORSO:] @ T * (-MIRROR_ARM)[:, None], ar[NTORSO:]))
    return positions @ R.T, R @ rotations, axes @ R.T


def dynamic(p, r, a, omega, dq, grip):
    # Adaptive rigid-body model including rotor inertia. Point Jacobians also
    # give the velocity and convective acceleration at either sole and the racket.
    c = p + np.einsum("ijk,ik->ij", r, grip.r)
    # Articulated-body angular and linear Jacobians plus centripetal terms.
    W, aj = np.broadcast_to(I, (len(c), DIM, DIM)), tree[:, :, None] * a
    A = np.concatenate((W, aj), axis=COLS)
    b = np.vstack((np.zeros_like(I), p[UNIT:]))
    lines = np.cross(b, np.vstack((I, a)))
    T = np.column_stack((np.ones((len(c), DIM)), tree))[:, :, None] * lines
    w, u = omega + aj.swapaxes(COLS, LAST) @ dq, T[:, DIM:].swapaxes(COLS, LAST) @ dq
    dynomega, vp = np.cross(w[UNIT:], a) * dq[:, None], np.cross(w, p) + u
    aa = tree @ dynomega
    ab = tree @ (np.cross(vp[UNIT:], a * dq[:, None]) + np.cross(p[UNIT:], dynomega))

    def jac(points, ids):
        J = T[ids] + np.cross(A[ids], points[:, None, :])
        v = np.cross(w[ids], points) + u[ids]
        acc = ab[ids] + np.cross(aa[ids], points) + np.cross(w[ids], v)
        return np.concatenate((W[ids], J), axis=COLS).swapaxes(COLS, LAST), v, acc

    L, v, acc = jac(c, slice(None))
    Lin, Ang = L.reshape(LAST, NV), A.swapaxes(COLS, LAST).reshape(LAST, NV - DIM)
    G = Lin.T * np.repeat(grip.m, DIM)
    tensor_world = r @ inertia @ r.swapaxes(COLS, LAST)
    H = (A @ tensor_world).swapaxes(COLS, LAST).reshape(LAST, NV - DIM).T

    # Inertia, gravity, centrifugal and gyroscopic terms with the current
    # per-link mass and centre estimates, including their parallel-axis terms.
    M = G @ Lin
    M[DIM:, DIM:] += H @ Ang
    M[BASE:, BASE:] += np.diag(armature)
    g = G @ (acc + GRAVITY * Z).ravel()
    gyro = np.cross(w, np.einsum('bij,bj->bi', tensor_world, w))
    g[DIM:] += H @ aa.ravel() + Ang.T @ gyro.ravel()
    foot = p[feet] + r[feet] @ np.array([0.034, ZERO, -0.037])
    J, fv, fd = jac(foot, feet)
    F = np.concatenate((J, np.pad(A[feet].swapaxes(COLS, LAST), (NO_PAD, NO_PAD, (DIM, ZERO)))), axis=COLS)

    # Linearize contact speed and face alignment at the projected impact point.
    def strike(n, pos, h, goal, base, offset, servo):
        d = np.sign(r[LAST, IX, IY]) * r[LAST, :, IY]
        dv = np.cross(w[LAST], d)
        da, dh = np.cross(aa[LAST], d) + np.cross(w[LAST], dv), np.cross(A[LAST], d)
        tip = p[LAST] + r[LAST] @ servo.tip
        jt, vt, at = jac(tip[None], [LAST])
        relative = pos - tip - h * (base + vt[FIRST])
        tangent = relative - (relative @ n) * n
        contact = tip + offset * bounded(tangent, DM)
        cp, cv, ca = jac(contact[None], [LAST])
        B = np.zeros((DIM, NV))
        B[IX], B[UNIT:, DIM:] = n @ cp[FIRST], dh[:, UNIT:].T
        # Shape the racket path in world coordinates before the final face servo.
        closing = vt[FIRST] + base
        T = max(.052, h)
        face = np.outer(n, n)
        plane = I - face
        accel = DOUBLE * relative / T**SQUARE
        flat = accel + servo.tip_brake * (DOUBLE * accel - DOUBLE * closing / T)
        through = TRIPLE * accel - DOUBLE * (goal * n - closing) / T
        aim = plane @ flat + servo.normal_weight * face @ through
        J = (plane + servo.normal_weight * face) @ jt[FIRST]
        rhs = aim - (plane + servo.normal_weight * face) @ at[FIRST]
        # The racket crosses a little earlier or later as the supporting foot settles.
        approach = cv[FIRST] + base
        slip = approach - (approach @ n) * n
        distance = relative @ n - HALF * h * (goal + HALF - approach @ n)
        closing_rate = max(6., .5 * (approach @ n + goal + .55) - servo.incoming @ n)
        offset_time = servo.turn_blend * bounded(distance / closing_rate, .018) + servo.impact_time
        # Recompute the tangent miss where the moving face and rebound
        # intersect, aiming for an earlier straight segment across this point.
        advance = goal + servo.speed_trim
        phase = np.clip((.21 - h) * 9, REST, FULL)
        pre = min(.024, .075 / max(advance, 2.)) * phase
        time_bias = offset_time * phase
        swept = relative + (servo.incoming - closing) * time_bias + pre * (closing - advance * n)
        horizon = max(.044, h + time_bias - pre)
        tangential = 3.42 * swept / horizon**2 + .65 * closing / horizon
        longitudinal = 6. * swept / horizon**2 - 2. * (advance * n - closing) / horizon
        if servo.point[IY] > REST and servo.point[IZ] < .54:
            # Arrive with the face sweeping level through the rising ball.
            rise = np.clip((servo.incoming[IZ] - 2.) * .79, REST, FULL)
            low = np.clip((.54 - servo.point[IZ]) * 4.65, REST, FULL)
            lift = low * (.53 + .47 * rise)
            tangential[IZ] += lift * (1.16 * swept[IZ] / horizon**2 - (1.45 * closing[IZ] + .38) / horizon)
        target_acc = plane @ tangential + servo.normal_weight * face @ longitudinal
        rhs += .66 * (target_acc - aim)
        h += offset_time
        nh, vh = max(servo.tilt_time, h), max(servo.speed_time, h)
        # Long, high rebounds need quicker face corrections as the racket accelerates.
        if servo.flight_duration > 1.274:
            vh = max(.0156, h)
            nh = max(DT, h)
        creep = np.clip((servo.flight_duration - servo.long_flight) * 9., REST, FULL)
        # Compensate for face closure on the rising backhand.
        side = FULL if servo.point[IY] > REST else REST
        ramp = side * np.clip(FULL - abs(servo.flight_duration - servo.clear_head) / servo.clear_width, REST, FULL)
        # Low contact and longer travel to the net require a steeper arc.
        ramp *= np.clip((-servo.point[IX] - 3.18) * 5, REST, FULL)
        lift = ramp * servo.clean_arc
        shift = servo.nz + servo.tilt_bias + creep * servo.bad_angle + lift
        # Flatten the arc of a rising forehand.
        if servo.point[IY] < REST and servo.flight_duration < 1.39:
            shift -= 0.031 * creep * np.clip((.944 - servo.point[IZ]) * 11., REST, FULL)
        # Correct the downward pull of a running forehand and the opening
        # of the racket at full extension on a high, wide backhand.
        spread = np.clip((pos[IY] - .91) * 11, REST, FULL) if servo.flight_duration > 1.21 else REST
        height = np.clip((servo.point[IZ] - .77) * 12., REST, FULL)
        sweep = spread * height * (FULL - creep)
        shift -= servo.reach_tilt * sweep
        shift -= .006
        if servo.flight_duration > 1.274:
            shift += .0025 - .003 * side
        if side > REST and pos[IZ] < -.11:
            low = np.clip((-.11 - pos[IZ]) * 6, REST, FULL) * np.clip((pos[IY] - .55) * 6, REST, FULL)
            goal += 0.15 * low
            shift += 0.012 * low
        shift += .004 * side + .24 * (servo.drag - .025)
        shift += .005 * np.clip((servo.flight_duration - 1.25) * 10., 0., 1.)
        goal += .315 - 1.6 * (grip.r[LAST, IZ] - .15)
        n = n - (0.018 * np.sign(servo.point[IY]) + 0.008 * base[IY]) * Y
        target = DOUBLE * (n + shift * Z - servo.feed * slip + .003 * slip[IZ] * Z - d - dv * nh) / nh**SQUARE - da
        # Reduce vertical face turnover while the wrist can still accelerate.
        turnover = .41 * np.clip((h - .021) * 31., REST, FULL)
        dz = n[IZ] + shift - .002 * slip[IZ] - d[IZ]
        target[IZ] += turnover * (FOUR * dz / nh - DOUBLE * dv[IZ]) / nh
        # Project the inverse mass at the approaching sweet spot onto
        # the normal. A light grip or a long moment arm needs extra speed.
        offset_j = jt[FIRST] + (0.73 if servo.flight_duration > 1.135 else HALF) * (cp[FIRST] - jt[FIRST])
        line = d @ offset_j
        response = np.linalg.solve(M, line)
        inertia_ratio = .057 * (line @ response)
        correction = bounded(6.6 * (inertia_ratio - .232), .73)
        if servo.flight_duration > 1.135:
            # Tilting acceleration of the racket under the contact impulse
            # has a tangential component, even at normal incidence.
            coupling = .057 * (offset_j @ response) - inertia_ratio * d
            correction_z = -0.001 * slip[IZ] + 0.003 - 0.004 * side + 0.23 * coupling[IZ]
            correction_y = 0.082 * coupling[IY]
            correction_z += 0.00085 * dv[IZ]
            correction_y += 0.0003 * dv[IY]
            fade = np.clip((0.069 - h) * 24.0, REST, FULL)
            target[IZ] += DOUBLE * fade * correction_z / nh**SQUARE
            target[IY] += DOUBLE * fade * correction_y / nh**SQUARE
            correction_push = np.clip((servo.flight_duration - 1.14) * 5., REST, FULL)
            goal += 0.13 + 0.19 * correction_push - 0.14 * side
            relative_speed = goal - servo.incoming @ n
            gain = np.clip(0.86 * relative_speed, 7.0, 11.2)
            correction = bounded(gain * (inertia_ratio - .232), 1.05)
        if servo.flight_duration > 1.274:
            # The wrist undertracks the final two angular accelerations.
            # Compensate earlier when the admissible flight is short.
            timing = np.clip((servo.flight_duration - 1.274) * 22.0, REST, FULL)
            early = np.clip((.094 - h) * 29.0, REST, FULL)
            rising = np.clip((servo.point[IZ] - .905) * 8., REST, FULL)
            bend = target[IZ] + da[IZ]
            correction_z = bounded(0.72 * bend, 120.0)
            open_face = 0.015 - 0.002 * side - 0.012 * rising
            target[IZ] += timing * early * (correction_z + DOUBLE * open_face / nh**SQUARE)
            goal += 0.16 * timing
        target[IX] = (
            goal + correction + servo.speed_trim + servo.extra_speed * creep
            + servo.speed_reserve * ramp - servo.speed_fade * sweep - n @ (cv[FIRST] + base)
        ) / vh - n @ ca[FIRST]
        if servo.flight_duration > 1.274 and h < 0.1:
            # Anticipate the loss of normal acceleration at high drive.
            demand = target[IX] + n @ ca[FIRST]
            offset_speed = 0.0059 * (demand - 43.0) + 1.3 * (inertia_ratio - .22)
            offset_speed += 0.097 - 0.1 * side + 0.12 * creep
            target[IX] += bounded(offset_speed, 0.68) / vh
        return (
            B, bounded(target, np.array([
                servo.impact_cap if servo.flight_duration <= 1.274 else 98.0, 155.0,
                258.0 if servo.flight_duration > 1.274 else 155.0
            ])), tangent, J, bounded(rhs, 115.)
        )

    Jsole = J

    def contact_servo(walker, q, R, pos, dd, tor, act, support):
        h = walker.hit
        center = walker.ball_point - pos
        velocity = walker.incoming
        tip = p[LAST] + r[LAST] @ walker.tip
        d = np.sign(r[LAST, IX, IY]) * r[LAST, :, IY]
        rate = np.cross(w[LAST], d)
        spin = w[LAST]
        J, u, acc = jac(tip[None], [LAST])
        current = u[FIRST] + walker.v
        # Servo tracking with approximately constant external force.
        duration = np.clip(h, .006, DT)
        eff = walker.kd * (HALF * duration) + walker.kp * (duration**2 / 6.)
        H = M.copy()
        H[BASE:, BASE:] += np.diag(eff)
        if support is not None:
            H += Jsole[support].T @ Jsole[support] * 9.
        center_speed = dq + HALF * duration * dd[BASE:NV]
        diff = np.clip(act, walker.lo, walker.hi) - q - HALF * duration * dq
        force = walker.kp * diff - walker.kd * dq - eff * dd[BASE:NV]
        lim = walker.lim / walker.limit_torque
        correction = bounded(force, lim) - .05 * center_speed - .19 * np.tanh(TRIPLE * center_speed) - tor
        mapping = np.linalg.solve(H, np.eye(NV)[:, BASE:])
        accs = dd[:NV] + walker.model_gain * (mapping @ correction)
        angular = aa[LAST] + accs[DIM:] @ A[LAST]
        d2 = np.cross(angular, d) + np.cross(spin, rate)
        accel = acc[FIRST] + J[FIRST] @ accs

        current_h = np.clip(h, REST, .05)
        for _ in range(DOUBLE):
            future_tip = tip + current_h * (current + HALF * current_h * accel)
            face = (d + current_h * (rate + HALF * current_h * d2))
            face /= norm(face)
            gap = center + (current_h - h) * velocity - future_tip
            speed = current + current_h * accel
            closing = speed - velocity
            adj = (gap @ face - .0385) / max(4., closing @ face)
            current_h = np.clip(current_h + adj, -.012, .07)
        gap = center + (current_h - h) * velocity - future_tip
        tangent = gap - (gap @ face) * face
        predicted = speed + np.cross(spin + current_h * angular, tangent)
        impact = tip + tangent
        Jc, _, _ = jac(impact[None], [LAST])
        dv = np.cross(A[LAST], d).T
        # Estimate effective mass in the prospective contact frame.
        qfuture = q + current_h * (dq + HALF * current_h * accs[BASE:NV])
        # Re-evaluate the nonlinear arm trajectory in the projected impact pose.
        t = np.clip(current_h, .001, .047)
        xyz = walker.v + t * accs[:DIM]
        turn_body = omega + t * accs[DIM:BASE]
        correction_t = min(t, DT)
        dacc = mapping @ (walker.kd * accs[BASE:NV] + walker.kp * dq)
        bend = correction_t**3 / 12 * dacc
        rot_step = t * HALF * (omega + turn_body) + bend[DIM:BASE]
        rotation_delta = np.cross(I, rot_step)
        future_R = (I + rotation_delta + HALF * rotation_delta @ rotation_delta) @ R
        poses = qfuture[ARM] + bend[BASE + ARM]
        pivots, orientations, axes = chain(poses)
        axes = axes @ future_R.T
        pivots = pivots @ future_R.T
        frame = future_R @ orientations[LAST]
        exact_center = pivots[LAST] + frame @ walker.tip
        exact_face = np.sign(frame[IX, IY]) * frame[:, IY]
        qd = dq[ARM] + t * accs[BASE + ARM]
        exact_spin = turn_body + qd @ axes
        exact_rate = np.cross(exact_spin, exact_face)
        exact_velocity = xyz + np.cross(turn_body, exact_center) + qd @ np.cross(axes, exact_center - pivots)
        exact_tip = exact_center + t * (walker.v + HALF * t * accs[:DIM])
        exact_gap = center + (t - h) * velocity - exact_tip
        dt = bounded((exact_gap @ exact_face - .0385) / max(4., (exact_velocity - velocity) @ exact_face), .004)
        exact_tangent = exact_gap - (exact_gap @ exact_face) * exact_face
        exact_shot = exact_velocity + np.cross(exact_spin, exact_tangent) + dt * accel
        exact_face += dt * exact_rate
        projected = np.clip((.053 - t) * 40., REST, FULL)
        face += projected * (exact_face - face)
        predicted += projected * (exact_shot - predicted)
        current_h += projected * dt
        # Effective mass in the moving contact frame, including recoil of the torso.
        recoil = Jc[FIRST] @ np.linalg.solve(M, Jc[FIRST].T @ face)
        e = 1.8 / (1. + .057 * recoil @ face)
        spin_rate = .36 + 0.65 * (walker.spin - .36)
        rotation = np.array([-velocity[IY], velocity[IX], REST]) * spin_rate
        slip = velocity - predicted - np.cross(rotation, face)
        slip -= (slip @ face) * face
        turn = rate + current_h * d2
        turn += projected * (exact_rate - turn)
        lateral = recoil - (recoil @ face) * face
        direction = face + .0015 * turn - .013 * lateral
        predicted_out = velocity + e * ((predicted - velocity) @ face) * direction - .11 * slip
        if current_h < .002 or current_h > walker.window_end or norm(tangent) > .145:
            return act
        # Differential map from a finite pulse of motor torque to ball velocity
        # after contact. Include the change in intercept time as the face moves.
        duration = min(current_h, DT)
        reach = current_h - HALF * duration
        basis = mapping[:, -NARM:] * duration
        V = Jc[FIRST] @ basis
        Fd = dv @ basis[DIM:] * reach
        offset = -(face @ V) * reach / max(6., closing @ face)
        Fd += np.outer(turn, offset)
        V += np.outer(accel, offset)
        unit = e * ((predicted - velocity) @ face)
        move = .13 * V + np.outer(face, (e - .13) * (face @ V))
        move += unit * Fd + np.outer(face, e * ((predicted - velocity) @ Fd))
        # With one more servo sample available the nominal acceleration will
        # tail off before contact. Offset this speed loss in the prediction.
        error = walker.goal_ball - predicted_out
        # Contact spin and wrist loading increase on a rising drive.
        pressure = np.clip((walker.flight_duration - 1.07) * 6., REST, FULL)
        rate = np.clip((current_h - .018) * 40., REST, FULL)
        error[IX] += -.042 + (.47 + .10 * (norm(walker.racket_velocity) - 4.7)) * rate
        error[IX] += .21 * (walker.v[IZ] + .05)
        error[IY] += .013 * turn[IY] - .13 * walker.v[IY]
        error[IZ] += .157 - .112 * pressure + .025 * rate
        error[IZ] += .068 * (velocity[IZ] - 2.64) + .11 * lateral[IZ]
        error[IZ] += 3.3 * (walker.drag - .025)
        error[IZ] -= .5 * (grip.r[LAST, IZ] - .15) + .6 * (.057 * (recoil @ face) - .20)
        # Adjust the impulse for off-axis wrist mass and for a late
        # crossing while the racket is still accelerating.
        late = bounded(current_h - h, .01)
        loft = np.clip((velocity[IX] + 6.5) * HALF, REST, FULL)
        error[IX] += 1.55 * (grip.r[LAST, IX] - .075) - .14 * walker.v[IZ] - 10 * late
        error[IX] += .085 * lateral[IZ] - .12 * loft
        error[IY] += .025 * walker.goal_ball[IY] + .035 * velocity[IY] - .02 * walker.v[IY]
        error[IZ] += .08 * loft - .04 * walker.v[IZ] + FOUR * late
        # Differentiate the landing with respect to launch velocity.
        # A change of elevation changes flight time and both horizontal
        # coordinates. Keep some control authority for net clearance.
        drop = max(REST, walker.ball_point[IZ] - BALL_RADIUS)
        fall = np.sqrt(walker.goal_ball[IZ]**SQUARE + DOUBLE * GRAVITY * drop)
        slope = 0.82 * walker.goal_ball[:PLANAR] / max(fall, FULL)
        error[:PLANAR] += slope * error[IZ]
        move[:PLANAR] += slope[:, None] * move[IZ]
        weights = np.array([walker.power, walker.direction, walker.elevation])
        adjust = move * weights[:, None]
        rhs = weights * error
        # Project on the actuator box, rebalancing the remaining drives.
        limits = lim[-NARM:]
        base = bounded(force[-NARM:], limits)
        qa = q[-NARM:]
        kp = walker.kp[-NARM:]
        origin = kp * (act[-NARM:] - qa) - force[-NARM:]
        lower = np.maximum(-limits, kp * (walker.lo[-NARM:] - qa) - origin) - base
        upper = np.minimum(limits, kp * (walker.hi[-NARM:] - qa) - origin) - base
        lower, upper = np.minimum(lower, REST), np.maximum(upper, REST)
        budget = np.array([4., 4., 3., 4., 2., 1., 1.]) * walker.strength
        last = np.zeros(NARM)
        for _ in range(TRIPLE):
            T = budget[:, None]**SQUARE * adjust.T
            update = last + T @ np.linalg.solve(adjust @ T + I, rhs - adjust @ last)
            change = np.clip(update, lower, upper)
            limited = abs(update - change) > .001
            if not limited.any():
                break
            last[limited] = change[limited]
            budget[limited] = REST
        gain = walker.gain * np.clip((walker.window_end - current_h) * 60., REST, FULL)
        act[-NARM:] += gain * change / kp

        return act

    grip.measure(r, L, A, v, w)
    return (
        M, g, F, foot, fv, np.hstack((fd, aa[feet])), w[feet],
        grip.m @ c / grip.m.sum(), grip.m @ v / grip.m.sum(), strike, contact_servo,
    )


class InertialObserver:
    """Bayesian inverse dynamics identification from consecutive servo ticks.

    Fit relative masses, the two variable centres of mass and motor gains
    together. Unknown contact impulses and noisy finite differences enter
    the observation covariance, so stance torques constrain the parameters
    only through the combinations consistent with both foot wrenches.
    """

    n = len(mass)
    ids = np.array([LARM, n - UNIT])
    arm_idx = slice(n, n + BASE)
    pk = slice(n + BASE, n + BASE + NJOINT)
    dk = slice(n + BASE + NJOINT, n + BASE + DOUBLE * NJOINT)
    motors = np.arange(NJOINT)
    var = np.r_[np.full(n, .130), np.full(DIM, .025), np.full(DIM, .05),
                np.full(NJOINT, .08), np.full(NJOINT, .06)]
    var[n - UNIT] = .11

    def __init__(self):
        self.m = mass.copy()
        self.r = com_offsets.copy()
        self.scale = 1.
        self.last = None
        self.cov = np.diag(self.var**SQUARE)
        self.state = np.zeros(len(self.var))
        # A common rescaling of all masses and both gains is poorly observable.
        # Fix the shared gain component, leaving the joint-specific variation.
        for idc in (self.pk, self.dk):
            self.cov[idc, idc] -= self.var[idc.start]**2 / NJOINT

    def measure(self, R, J, A, v, omega):
        self.kin = R[self.ids], J, A[self.ids], v, omega

    def update(self, walker, obs, dq, Om, M, g, F, sole):
        # Estimate the fixed inertial parameters during the initial
        # motion, then reuse the converged fit across support changes.
        if walker.index > 185:
            return
        velocity = np.r_[walker.v, Om, dq]
        now = velocity, obs["joint_pos"], M, g, self.kin, F, sole
        previous, self.last = self.last, now
        if previous is None or abs(walker.hit) < .046:
            return
        before, old, prev_M, prev_g, prev_kin, prev_F, height = previous
        acc = (velocity - before) / DT
        D = HALF * (M + prev_M)
        # Position differences integrate velocity exactly for the damper,
        # even across fast joint transients at heel strike and toe-off.
        current = obs["joint_pos"]
        delta = current - old
        speed = delta / DT
        mean = HALF * (current + old) - DT / 12 * (dq - before[BASE:])
        # Integrate transient motion using a local damped inertial
        # response. Dissipation front-loads each motor's acceleration.
        average = HALF * (dq + before[BASE:])
        resistance = walker.kd + .05
        change = resistance * (dq - before[BASE:]) + DT * walker.kp * average
        support = np.minimum(sole, height) < .025
        inverse = np.linalg.inv(D)
        if support.any():
            foot = (.5 * (F[support] + prev_F[support]))[:, :DIM, :].reshape(LAST, NV)
            response = foot @ inverse
            inverse -= response.T @ np.linalg.solve(response @ foot.T + .019 * np.eye(len(foot)), response)
        free = inverse[BASE:, BASE:]
        shift = DT / 12 * free @ change
        offset = (DT**2 / 60) * (free @ (resistance * (free @ (resistance * shift))))
        predicted = average + shift / (1 + abs(offset) / (.025 + abs(shift))) + .00025 * acc[BASE:]
        mix = 0.88 * np.clip(.92 - .37 * abs(shift), .18, .92)
        mix[:WAIST] *= .37
        speed = speed + mix * (predicted - speed)
        spring = self.kp * (obs["last_action"] - mean + .00025 * speed)
        damper = -self.kd * (speed - .0005 * acc[BASE:])
        effort = spring * (1 + self.state[self.pk]) + damper * (1 + self.state[self.dk])
        slew = HALF * (walker.kp * delta + walker.kd * (dq - before[BASE:]))
        limit = walker.lim / walker.limit_torque
        fringe = np.maximum(REST, abs(effort) + abs(slew) - limit)
        loss = fringe**2 / (4 * abs(slew) + .001)
        effort = np.where(abs(effort) - abs(slew) < limit, effort - np.sign(effort) * loss, bounded(effort, limit))
        mid = HALF * (dq + before[BASE:])
        friction = .18 * np.tanh(4 * mid) + .05 * mid
        residual = -D @ acc - HALF * (g + prev_g)
        residual[BASE:] += effort - friction

        R, J, A, _, spin = [HALF * (x + y) for x, y in zip(self.kin, prev_kin)]
        linear = acc[:DIM] + (self.kin[TRIPLE] - prev_kin[TRIPLE]) / DT + GRAVITY * Z
        alpha = (self.kin[FOUR] - prev_kin[FOUR]) / DT
        B = np.zeros((NV, len(self.state)))
        B[:, :self.n] = np.einsum("baj,ba,b->jb", J, linear, mass)
        for k, idx in enumerate(self.ids):
            w = spin[idx]
            convect = np.cross(I, alpha[idx]) + np.outer(w, w) - I * (w @ w)
            block = slice(self.n + DIM * k, self.n + DIM * (k + UNIT))
            matrix = J[idx].T @ convect
            matrix[DIM:] += np.cross(linear[idx], A[k])
            B[:, block] = self.m[idx] * matrix @ R[k]
        free = 1 - np.clip(fringe / (2 * abs(slew) + .001), 0., 1.)
        B[BASE + self.motors, self.pk.start + self.motors] = -spring * free
        B[BASE + self.motors, self.dk.start + self.motors] = -damper * free

        # The base acceleration and contact wrenches are nuisance variables.
        var = np.full(NV, 18.)
        var[:DIM] = 79.
        var[DIM:BASE] = 6.
        C = (D * var) @ D.T
        contact = np.minimum(sole, height) < .027
        foot = (.5 * (F[contact] + prev_F[contact])).reshape(LAST, NV)
        if len(foot):
            loads = np.tile([600., 600., 1400., 50., 100., 45.], int(contact.sum()))
            nuis = foot.T * loads
            C += nuis @ nuis.T
        err = .0042 * self.kp + .11 + .011 * abs(effort) + .007 * abs(mid)
        err += .028 * abs(slew) + .18 * fringe
        err[:WAIST] += .27
        sigma2 = .165 * (1. - mix)**2 + mix**2 * (.013 + .054 * abs(shift))
        err = np.sqrt(err**SQUARE + sigma2 * walker.kd**SQUARE)
        C.flat[::NV + 1] += np.r_[np.full(DIM, 4.), np.ones(DIM), err**SQUARE]

        # Debias acceleration regressors using their conditional mean given
        # the torque residuals. The strongest uncertainty is vertical motion.
        pred = B @ self.cov
        S = C + pred @ B.T
        precision = np.linalg.inv(S)
        normalized = precision @ residual
        # Reject self-collisions, unmodelled impacts and joint-stop loads.
        residual_std = abs(normalized) / np.sqrt(precision.diagonal())
        robust = np.maximum(1., residual_std / 2.6)
        if max(robust) > 1.:
            C.flat[::NV + 1] += (robust**2 - 1) * 3 / precision.diagonal()
            normalized = np.linalg.solve(C + pred @ B.T, residual)
        adjust = var * (D.T @ normalized)
        B[:, :self.n] += np.einsum("baj,ba,b->jb", J, J @ adjust, mass)
        for k, idx in enumerate(self.ids):
            block = slice(self.n + DIM * k, self.n + DIM * (k + UNIT))
            corrected = self.m[idx] * np.cross(J[idx] @ adjust, A[k])
            B[DIM:, block] += corrected @ R[k]
            # The angular acceleration used in the CoM regressor shares
            # the same endpoint errors as the spatial wrench.
            angular = A[k].T @ adjust[DIM:]
            B[:, block] += self.m[idx] * (J[idx].T @ np.cross(I, angular)) @ R[k]
        # Correct errors in the directly observed damping regressor.
        change = sigma2 * self.kd * walker.kd * normalized[BASE:]
        B[BASE + self.motors, self.dk.start + self.motors] += change * free
        pred = B @ self.cov
        S = C + pred @ B.T
        gain = np.linalg.solve(S, pred)
        correction = gain.T @ residual
        alpha = min(1., 1. / max(1., np.max(abs(correction) / self.var)))
        self.state += alpha * correction
        self.cov -= alpha * (gain.T @ pred)
        self.state = bounded(self.state, self.var * 1.85)
        self.m = mass * (1 + self.state[:self.n])
        self.scale = self.m.sum() / mass.sum()
        self.r[self.ids] = com_offsets[self.ids] + self.state[self.arm_idx].reshape(-1, DIM)
        walker.kp = self.kp * (1 + self.state[self.pk])
        walker.kd = self.kd * (1 + self.state[self.dk])


def angle(R):
    skew = R - R.swapaxes(LAST, -DOUBLE)
    return skew[..., [IZ, IX, IY], [IY, IZ, IX]] / DOUBLE


def rz(yaw):
    cs, sn = np.cos(yaw), np.sin(yaw)
    return np.array([[cs, -sn, ZERO], [sn, cs, ZERO], [ZERO, ZERO, UNIT]])


def norm(u):
    return np.sqrt(u @ u)


def limit(u, bound):
    return u / max(UNIT, norm(u) / bound)


class Walker:
    """Alternating support and flight with capture-point braking at 50 Hz."""

    bend_weight = .56
    bend_preview = .084
    bend_margin = .388
    bend_gain = 660.
    bend_kd = 9.

    # One step includes both the loaded stance and the planned flight interval.
    stance_period_ticks, flight_ticks = 10, 2
    zphase = 0.001
    zoffset = -0.006
    load = 1.04
    launch_ticks = 9
    launch_flight_ticks = 2

    press_len = 17
    launch_width = .103
    narrow = .03
    kick_shift = .007
    launch_height = .652
    first_placement = .128

    max_adjust = .52
    settle = 0.07
    smooth = 0.55
    blend = .85
    threshold = .038
    foot_drop = 470
    rescue = 38
    safety = 1.16
    balance_speed = 1.78
    side_step = 0.126
    decel_step = 0.166
    lead_back = 0.0225
    look_turn = .35

    slew = 0.74
    cap_step = .298
    initial_acc = 8
    lean_gain = .18
    stance_preview = .90
    lean = 0.1
    back = .245
    front = .315
    height = 0.677
    placement = 0.152
    accel_step = 0.2
    width = 0.073
    lift = 0.026
    swing_weight = 0.392
    knee_bound = 0.46
    knee_w = 0.134
    damping = 0.68
    zweight = 1.12
    timing = 0.005
    lead_time = 0.012
    limit_torque = .96

    load_cost, torque_cost = .15, .3

    tilt_time, speed_time, impact_cap = 0.024, 0.018, 89.0
    nz, speed_trim, feedback_window = -FACE_BIAS, .805, 0.078
    yaw_kd, yaw_limit, yaw_kp, hit_kd = 21., 45., 310., 45
    tilt_limit = 35.0
    left = [0.15, 0.66, 0.08, 0.78]
    waist_weight = 0.36

    def __init__(self, obs, task_info):
        self.grip = InertialObserver()
        self.tip = np.asarray(task_info["racket_center_in_right_wrist"])
        self.index = ZERO
        self.v = np.zeros(DIM)
        self.reference_momentum = REST
        self.kp, self.kd, self.rest = [np.array(task_info[k]) for k in ("kps", "kds", "default_joint_qpos")]
        self.grip.kp, self.grip.kd = self.kp.copy(), self.kd.copy()
        self.lim = np.asarray(task_info["torque_limit"]) * self.limit_torque
        self.lo, self.hi = [np.asarray(task_info[k]) for k in ("joint_low", "joint_high")]
        self.balance_velocity, self.predicted_accel = np.zeros(PLANAR), np.zeros(PLANAR)
        self.q, self.dq = obs["joint_pos"].copy(), obs["joint_vel"].copy()
        self.omega = obs["ang_vel"]
        self.attitude = None

        # Rectangular sole, torsional friction and vertical load limits.
        u, dx, dy = 0.86, 0.072, 0.023
        x, y, z = np.array(np.meshgrid(foot_sign, foot_sign, foot_sign)).reshape(DIM, LAST)
        rows = np.column_stack((dy * x, dx * y, np.full_like(x, -u, dtype=float) * (dx + dy), u * x * z, u * y * z, z))
        C = np.vstack((np.eye(WRENCH), -np.eye(WRENCH)))
        C[np.arange(len(C)) % WRENCH != IZ, IZ] = -np.array([u, u, dy, dx, 0.05] * NFEET)
        C.reshape(LAST, WRENCH, WRENCH)[:, :DIM] *= self.load_cost
        limits = np.zeros(len(C) + len(rows))
        limits[[IZ, WRENCH + IZ]] = np.array([600.0, -140.0]) * self.load_cost
        cross = np.zeros((FOUR, WRENCH))
        cross[:, :PLANAR] = np.array(np.meshgrid(foot_sign, foot_sign, indexing="ij")).reshape(PLANAR, LAST).T
        cross[:, IZ] = -0.94
        cross *= 0.2
        self.cone = np.vstack((C, rows, cross)), np.r_[limits, np.zeros(len(cross))]

        self.rest[RARM:RARM + FOUR] = [.18, -.38, 0., .67]
        self.rest[WAIST:LARM] = ZERO
        self.tilt = np.zeros(PLANAR)
        self.goal = np.zeros((NFEET, PLANAR))
        self.first_swing = int(obs["root_pos"][IY] > self.hand)
        self.momentum = REST
        self.cmd = np.zeros(PLANAR)
        self.yaw_ref = REST
        self.rest[LARM:LARM + FOUR] = self.left

    weight_toe = .04
    weight_brake = .024
    pitch_radius = .08
    roll_radius = .032
    twist = 0.83
    toe_press = .16

    eye = 0.201
    hunt = 0.273
    normal_weight = 0.31

    tip_brake = 0.11
    head_speed = 0.68
    pitch_strength = 1.1
    yaw_strength = 0.45

    turn_blend = 0.86
    impact_time = .0008
    feed = 0.005
    tilt_bias = 0.007

    swing_max = 7.2
    slip_end = ZERO
    brake_max = 135.0
    plant_span = 0.316
    leg_span = 0.315
    radial_brake = 72.0
    fast_cap = 2.18
    fast_step = .208
    cross_max = 1.13
    fast_lag = .2
    long_flight = 1.28
    clean_arc = 0.022
    clear_head = 1.196
    clear_width = 0.033
    speed_reserve = -0.1

    bad_angle = -0.015
    extra_speed = 0.27

    reach_tilt = 0.012

    speed_fade = 0.21
    force_gain = .081
    sole = 0.057
    force_cost = 0.083
    hand = -0.62
    start_rate = 0.093
    start_angle = 1.34
    start_side = .94
    accelerate = 0.67
    hips = 1.52
    rate = 0.065
    sideways = .79
    ahead = .1
    rotate = .32
    cover = .47
    yaw_drive = .85

    step_reach = 0.295
    side_pull = 1.05
    guard_speed = 2.1
    forward_push = .254

    knee_margin = .08

    # Receding-horizon lateral acceleration over the next support exchanges.
    # Plan both the impact point and the return to a neutral split step.
    path_speed = 1.77
    path_goal = 0.072
    path_blend = 0.97
    path_push = 2.62

    model_gain = .75
    window_end = .044
    correction_window = .058
    power, direction, elevation = 6.8, 9.6, 9.5
    strength, gain = 1.72, 1.04

    def foot_plan(self, center, velocity, tau, period, stance, alignment):
        """Plan lateral velocity at the next support exchange from the projected COM."""
        offset, recover, side, end = self.interception
        # The load is distributed over the supported part of each step.
        # An impulse in flight cannot change the centre of mass trajectory.
        strike = max(0., self.hit - tau)
        split = max(REST, end + 0.187 - tau)
        t = np.array([strike, split])
        n = max(1, int(np.ceil(max(t) / period)))
        starts = period * np.arange(n)
        dt = t[:, None] - starts
        loaded = np.clip(dt, 0., stance)
        V = (period / stance) * loaded
        P = V * (dt - .5 * loaded)
        # Forecast the displacement that can be generated from the next
        # support, assuming a saturated push followed by constant speed.
        direction = side * velocity
        outward = 3.53 if side > REST else 3.1
        # Only the forward component along the pelvis can supply
        # the extra drive of a running step through a backhand.
        drive_speed = 1.52 + 0.1 * alignment if side > REST else 1.81
        powered = np.clip((drive_speed - direction) / outward, REST, strike)
        reach = direction * strike + outward * powered * (strike - HALF * powered)
        gap = side * (offset - center)
        running = np.clip((gap - .82 - reach + .42) * 2.6, REST, FULL) if strike > .012 else REST
        aim = offset - side * (0.572 + 0.054 * np.clip(gap - .45, REST, FULL))
        pos = np.array([aim, recover]) - center - t * velocity
        rate = np.array([side * (-.13 + .14 * running), REST]) - velocity
        # Allow momentum to take the place of position at the split step.
        P[UNIT] += 0.29 * V[UNIT]
        pos[UNIT] -= 0.29 * velocity
        # Price the braking effort of a late swing. For balls beyond
        # the current support's reachable region, keep balance for recovery.
        gap_error = gap - .96 - reach
        commit = np.clip((0.17 - gap_error) / 0.2, REST, FULL)
        weights = np.array([commit / self.path_goal, 1 / .19, commit / 0.55, 1.36])
        if strike < .012:
            weights[0] = weights[2] = 0.
        A = np.vstack((P, V)) * weights[:, None]
        b = np.concatenate((pos, rate)) * weights
        H = A.T @ A + 0.055 * np.eye(n)
        rhs = A.T @ b
        # Project successive violating acceleration and speed constraints
        # onto the closest admissible push-off for that step.
        increments = period * np.tri(n)
        amax, amin = 3.53, -3.1
        a = np.linalg.solve(H, rhs)
        for _ in range(5):
            limits = np.clip(a, amin, amax)
            stages = velocity + increments @ limits
            active = abs(a - limits) > .04
            fast = abs(stages) > self.path_speed + .03
            if not active.any() and not fast.any():
                break
            E = increments[fast]
            H.flat[::n + 1] += 3. * active
            rhs += 3. * limits * active
            H += 12. * E.T @ E
            rhs += 12. * E.T @ (bounded(stages[fast], self.path_speed) - velocity)
            a = np.linalg.solve(H, rhs)
        early = np.clip((strike - .4) * 4, REST, FULL)
        gain = 0.487 + 0.095 * early * running
        command = velocity + gain * np.clip(a[0], amin, amax)
        return bounded(command, self.path_push)

    def step(self, obs, cmd):
        """Track the planned stride and swing with constrained inverse dynamics."""
        step = self.index
        self.index += 1
        q, dq = obs["joint_pos"].copy(), obs["joint_vel"]
        omega, R = obs["ang_vel"], quat(obs["root_quat"])
        delta = np.cross(I, (omega + self.omega) * HALF_DT)
        R = R @ (I + delta + HALF * delta @ delta)
        if self.attitude is not None:
            speed = norm(omega + self.omega) * HALF_DT
            advance = sin(speed) / max(speed, 1e-8)
            predicted = self.attitude @ (I + advance * delta + ((1 - cos(speed)) / max(speed * speed, 1e-12)) * delta @ delta)
            correction = 0.27 * angle(R @ predicted.T)
            skew = np.cross(I, correction)
            R = (I + (skew + HALF * skew @ skew) / (1 + QUARTER * (correction @ correction))) @ predicted
        self.attitude = R
        self.omega = omega
        delta = self.q + HALF_DT * (self.dq + dq) - q
        q[:WAIST] += .42 * delta[:WAIST]
        q[WAIST:] += 0.74 * delta[WAIST:]
        self.q, self.dq = q, dq
        Om = R @ omega
        p, r, a = kin(q, R)
        M, g, F, ft, fv, fd, w, c, v, strike, contact_servo = dynamic(p, r, a, Om, dq, self.grip)
        yaw = np.arctan2(R[IY, IX], R[IX, IX])
        if step < self.launch_ticks:
            num, phase = ZERO, step
        else:
            num, phase = divmod(step - self.launch_ticks, self.stance_period_ticks)
            num += UNIT
        takeoff = step < self.press_len
        i = (num + self.first_swing) % NFEET
        j = UNIT - i
        T = (self.launch_ticks if not num else self.stance_period_ticks) * DT
        tf = (self.launch_flight_ticks if not num else self.flight_ticks) * DT
        ts = T - tf
        t = phase * DT
        flying = t >= ts - 1e-6
        contact = np.eye(NFEET)[j]

        # Delayed motion capture, corrected with the support velocity and
        # angular momentum about the center of mass.
        dz = ft[:, IZ] - .09 * abs(r[feet, IZ, IX]) - .03 * abs(r[feet, IZ, IY])
        support = np.argmin(dz)
        if dz[j] - dz[support] < .012:
            support = j
        L = M[DIM:BASE, DIM:] @ np.r_[Om, dq] - np.cross(c, v * self.grip.m.sum())
        l = np.array([L[IY], -L[IX]]) / (self.grip.m.sum() * .63)
        # The horizontal observer tracks angular momentum about the ground.
        self.balance_velocity += self.predicted_accel * DT
        meas = obs["root_pos"] + (self.last_center if step else c)
        self.last_center = c
        if not step:
            self.pos = meas.copy()
            self.vz = REST
        res = meas - self.pos
        self.balance_velocity += res[:PLANAR] * 3.5
        self.pos[:PLANAR] += .42 * res[:PLANAR] + (self.balance_velocity - l) * DT
        self.vz += 7 * res[IZ]
        self.pos[IZ] += .55 * res[IZ] + self.vz * DT
        pos = self.pos - c
        vc = v - fv[support]
        if pos[IZ] + dz[support] < .008 and not flying:
            self.balance_velocity += .22 * bounded(vc[:PLANAR] + l - self.balance_velocity, .23)
            self.vz += .4 * bounded(vc[IZ] - self.vz, .42)
            pos[IZ] -= .32 * (pos[IZ] + dz[support] + .011)
        vel = self.balance_velocity.copy()
        self.v = np.r_[vel - l, self.vz] - v
        world = pos + ft

        launching = np.clip((self.accelerate - obs["time"]) * FOUR, REST, FULL)
        target_yaw = self.hips + launching * (self.start_angle - self.hips)
        local = rz(yaw)[:PLANAR, :PLANAR]
        along, across = vel @ local
        slip = abs(across)
        if norm(vel) > 1.15:
            angle_v = atan2(vel[IY], vel[IX]) % pi
            target_yaw += bounded(angle_v - target_yaw, self.rotate)
        self.yaw_ref += bounded(np.clip(target_yaw, yaw - .67, yaw + .67) - self.yaw_ref, self.rate + launching * (self.start_rate - self.rate))
        danger = np.clip(slip - .5, 0., 1.)
        redline = self.balance_speed + self.burst * (self.fast_cap - self.balance_speed)
        if self.interception is not None:
            tau = T - t
            rem = max(0., tau - tf)
            freq = np.sqrt(16 * T / ts)
            C, S = np.cosh(freq * rem), np.sinh(freq * rem)
            d = c[IY] - ft[j, IY]
            vp = C * vel[IY] + freq * S * d
            center = world[j, IY] + C * d + S * vel[IY] / freq + (tau - rem) * vp
            impact_y, _, stroke_side, _ = self.interception
            alignment = np.clip((R[IY, IX] - 0.56) / 0.23, REST, FULL)
            velocity = self.foot_plan(center, vp, tau, T, ts, alignment)
            cmd[IY] += self.path_blend * (velocity - cmd[IY])
            # Keep lateral force in reserve when a fast backhand
            # and a depth correction demand the same support.
            rush = abs(vel[IY])
            caution = np.clip((rush - 1.04) * 1.44, REST, FULL)
            cmd[IX] = bounded(cmd[IX], 1.29 - .73 * caution)
            if vel[IY] * cmd[IY] > REST and rush > 1.5:
                ceiling = max(.12, 1.83 + 3.0 * (1.72 - rush))
                cmd[IY] = bounded(cmd[IY], ceiling)
        xy = cmd @ local
        side_cap = self.sideways + launching * (self.start_side - self.sideways) + self.burst * (self.cross_max - self.sideways)
        xy[IY] = bounded(xy[IY], side_cap) - DOUBLE * (across - bounded(across, side_cap))
        xy[IX] *= FULL - self.cover * danger
        self.cmd += limit(local @ xy - self.cmd, self.slew)
        cmd = self.cmd
        lean_ref = self.lean
        self.tilt += self.lean_gain * (limit((cmd - vel) * lean_ref, lean_ref) - self.tilt)
        root = angle(R @ rz(-self.yaw_ref))
        root[:PLANAR] -= np.array([-self.tilt[IY], self.tilt[IX]]) * HALF
        root[IX] += 0.022 * self.bow + (.101 + 0.077 * self.edge_reach) * self.extension
        depth = 0.05 * self.bow
        deficit = self.height - depth - pos[IZ] - .065 * self.v[IZ]
        # A sudden loss of support calls for an earlier touchdown
        # and a larger extension impulse before the pelvis bottoms out.
        sink = np.clip((0.516 - pos[IZ] - 0.12 * self.v[IZ]) * 16., REST, FULL)
        if flying and deficit > self.threshold and pos[IZ] + dz[j] + .011 < .009 + 0.035 * sink:
            flying = False
        # Match the vertical impulse of stance to the planned flight time.
        stance_acc = GRAVITY * tf / ts
        acc = -GRAVITY if flying else stance_acc * self.load
        vz = stance_acc * (t - ts * HALF)
        z = (self.launch_height if not num else self.height) + HALF * stance_acc * (t - ts * HALF)**SQUARE
        z -= depth
        zdd = np.clip(320 * (z - pos[IZ]) + 24 * (vz - self.v[IZ]), -7, 9 + 12 * sink) + acc
        G, D = np.eye(NV + NFEET * WRENCH), np.column_stack((M, -F.reshape(LAST, NV).T))
        des = np.r_[limit((cmd - vel) * 6, self.initial_acc), zdd, -axial(380, 180) * root - axial(32, 19) * Om]
        ddq = (self.rest - q) * 160 - 24 * dq
        aq, av, aa = self.upper
        ddq[ARM] = aa + ARM_KD * (av - dq[ARM]) + 920 * (aq - q[ARM])
        # Anticipate right hand contact with the thigh during a compact backhand.
        if self.point is not None and self.point[IZ] < pos[IZ] - 0.18 and self.point[IY] > pos[IY] and 0.08 < self.hit < 0.52:
            hand = p[LAST] + DM * r[LAST, :, IX]
            thigh = NLEG + HIP_YAW + UNIT
            gap = hand - p[thigh]
            radius = norm(gap)
            if radius < 0.188:
                arms = (hand - p[UNIT:]) * tree[LAST, :, None] - (p[thigh] - p[UNIT:]) * tree[thigh, :, None]
                jac = np.cross(a, arms) @ (gap / radius)
                pitch = slice(RARM, RARM + FOUR)
                axis = jac[pitch]
                need = 1540 * (0.159 - radius) - 55.0 * (jac @ dq) - axis @ ddq[pitch]
                ddq[pitch] += np.clip(need, REST, 42) * axis / (axis @ axis + .03)
        # Regulate trunk attitude and angular velocity in world coordinates.
        ar0 = rot(Z, aq[YAW])
        ar1 = ar0 @ rot(X, aq[ROLL])
        ar2, axes = ar1 @ rot(Y, aq[PITCH]), np.stack((Z, ar0[:, IX], ar1[:, IY]))
        goal, rates = av[:NTORSO] @ axes, dq[WAIST:LARM, None] * a[WAIST:LARM]
        spin = Om + rates.sum(axis=ROWS)
        alpha = aa[:NTORSO] @ axes + np.cross(av[YAW] * Z, goal) + np.cross(av[ROLL] * axes[ROLL], av[PITCH] * axes[PITCH])
        error = angle(ar2 @ r[WAIST + NTORSO].T)
        yaw_error = bounded(aq[YAW] - yaw, 2.25) - q[WAIST]
        if abs(yaw_error) > HALF:
            error[IZ] = yaw_error
        ddq[WAIST:LARM] = alpha + ARM_KD * (goal - spin) + 900 * error - np.cross(Om + rates.cumsum(axis=ROWS), rates).sum(axis=ROWS)
        G[UPPER: UPPER + NTORSO, DIM:BASE] = I
        G[UPPER: UPPER + NTORSO, UPPER: UPPER + NTORSO] = a[WAIST:LARM].T
        impact = np.clip((0.38 - self.hit) / 0.225, ZERO, UNIT) * np.clip((self.hit + POST_BOUNCE) / (QUARTER * SWING_WINDOW), ZERO, UNIT)
        frac = .72 + .24 * impact
        G[UPPER + IZ, DIM + IZ] = frac
        kp = self.yaw_kp + (self.hit_kd**SQUARE * 0.47 - self.yaw_kp) * impact
        kd = self.yaw_kd + (self.hit_kd - self.yaw_kd) * impact
        # A runner can arrive with the trunk still uncoiling. Correct the
        # backhand winding lag while there is time to brake the waist.
        load = REST
        if (
            self.point is not None and self.normal[IY] < -0.31 and self.point[IY] > pos[IY]
            and self.point[IZ] < pos[IZ] - .15 and 0.077 < self.hit < 0.473
        ):
            load = np.clip((error[IZ] - 0.23) * 10, REST, FULL)
        turn_gain = REST
        if self.point is not None and self.point[IY] > pos[IY]:
            lag = np.clip((error[IZ] - .10) * 4, REST, FULL)
            width = self.point[IY] - pos[IY] - .75 * min(self.hit, .44) * vel[IY]
            stretch = np.clip((width - .77) * 10, REST, FULL)
            turn_gain = .45 * lag * stretch * np.clip((self.hit - .10) * 8, REST, FULL)
        elif self.point is not None:
            lag = np.clip((-error[IZ] - .28) * 4, REST, FULL)
            width = pos[IY] - self.point[IY] + .75 * min(self.hit, .44) * vel[IY]
            stretch = np.clip((width - .76) * 10, REST, FULL)
            turn_gain = .48 * lag * stretch * np.clip((self.hit - .11) * 8, REST, FULL)
        turn_limit = self.yaw_limit + 44 * load
        ddq[WAIST + IZ] = alpha[IZ] + bounded(kp * (error[IZ]) + kd * (goal[IZ] - spin[IZ] + (UNIT - frac) * Om[IZ]), turn_limit)
        ddq[WAIST: WAIST + PLANAR] = bounded(ddq[WAIST: WAIST + PLANAR], self.tilt_limit)
        ff, fw, fdd, wc = np.zeros((FOUR, NFEET, WRENCH))
        # Preview the remaining supported and ballistic portions of a step.
        tau = T - t
        rem = max(REST, tau - tf)
        freq = np.sqrt(16 * T / ts)
        C, S = np.cosh(freq * rem), np.sinh(freq * rem)
        d = c[:PLANAR] - ft[j, :PLANAR]
        vp = C * vel + freq * S * d
        center = world[j, :PLANAR] + C * d + S * vel / freq + (tau - rem) * vp
        for k in (i, j):
            swing = k == i or flying
            stepvel = self.v + fv[k]
            angle_ref = self.yaw_ref + bounded(target_yaw - self.yaw_ref, self.look_turn if swing else REST)
            tilt = angle(r[feet[k]] @ rz(-angle_ref))
            fdd[k, DIM:] = -tilt * 520 - w[k] * 34
            if swing:
                if k == j:
                    tau += T
                    d = center - self.goal[i]
                    C, S = np.cosh(freq * ts), np.sinh(freq * ts)
                    vnext = C * vp + freq * S * d
                    center = self.goal[i] + C * d + S * vp / freq + tf * vnext
                    vp = vnext
                s = foot_sign[k]
                frame = rz(angle_ref)[:PLANAR, :PLANAR]
                speed_ref = cmd - self.ahead * (vp - vel)
                speed_ref -= self.safety * (vp - limit(vp, redline - .22 * danger))
                # Reserve part of the available stopping impulse for
                # depth changes when planting on a diagonal.
                safe_speed = 1.51 - 0.32 * min(.8, abs(vp[IX]))
                # Accelerate into a long backhand if the interception
                # error is still growing and the pelvis is over the stance.
                if self.interception is not None and stroke_side > REST:
                    remain = max(REST, self.hit - tau)
                    gap = impact_y - center[IY] - vp[IY] * remain
                    reach = min(.5 * 3.53 * remain**SQUARE, max(REST, 1.67 - vp[IY]) * remain)
                    error = gap - reach
                    load = np.clip((error - 0.77) * 5., REST, FULL)
                    load *= np.clip((self.hit - 0.14) * FOUR, REST, FULL)
                    load *= np.clip((pos[IZ] - .604) * 25., REST, FULL)
                    load *= alignment
                    safe_speed += 0.243 * load
                    safe_speed += 1.31 * load * max(REST, safe_speed - vp[IY])
                # Open room for the forehand when the incoming path
                # crosses inside the current stance during recovery.
                if self.interception is not None and stroke_side < REST:
                    offset = impact_y - pos[IY] - 0.14 * vel[IY]
                    crowd = np.clip((offset + 0.065) * FOUR, REST, FULL)
                    crowd *= np.clip((self.hit - .15) * FOUR, REST, FULL)
                    safe_speed += 0.26 * crowd
                    safe_speed += 1.28 * crowd * max(REST, safe_speed - vp[IY])
                overspeed = max(REST, vp[IY] - safe_speed)
                speed_ref[IY] = min(speed_ref[IY], safe_speed - 1.8 * overspeed)
                vs = frame.T @ vp
                urge = frame.T @ (vp - speed_ref)
                cap = self.forward_push if not num else (self.decel_step if urge[IX] * vs[IX] > 0 else self.accel_step)
                kp = self.first_placement if takeoff else self.placement
                lateral = self.launch_width if takeoff else self.side_step
                cap += self.burst * (self.fast_step - cap)
                kp += self.burst * (self.fast_lag - kp)
                adj = bounded(kp * urge, np.array([cap, lateral]))
                lead = (HALF * ts + self.lead_time) * vs + adj
                lead[IX] += (self.lead_back - self.lead_time) * min(REST, vs[IX])
                across = frame.T @ c[:PLANAR]
                end = self.stance_preview * vs[IX] * ts - across[IX]
                lead[IX] = np.clip(lead[IX], end - self.cap_step, end + self.cap_step + .065)
                lead[IY] += s * (self.width - self.narrow if takeoff else self.width)
                foot_delta = frame.T @ ((world[j, :PLANAR] if k == i else self.goal[i]) - center)
                lead[IY] = s * np.clip(lead[IY] * s, max(-.08, foot_delta[IY] * s + .096), .35)
                brake = (
                    np.clip((vs[IX] - 1.04) * 1.9, REST, FULL) * np.clip(urge[IX] * 1.56, REST, FULL)
                    if self.interception is not None else REST
                )
                # Continue to plant ahead of the capture point after
                # contact if momentum is still carrying the player outward.
                reversal = np.clip((vs[IX] - 0.96) * 2.8, REST, FULL)
                reversal *= np.clip((urge[IX] - .88) * 1.25, REST, FULL)
                # Reserve this stronger plant for excess drift after
                # the stroke, beyond the ordinary capture region.
                outward = pos[IY] + .35 * vel[IY]
                reversal *= np.clip((outward - 1.26) * FOUR, REST, FULL)
                reversal *= np.clip((-self.hit - 0.19) * 15., REST, FULL)
                brake = max(brake, reversal)
                lead[IX] += 0.07 * reversal
                reach = self.front + 0.06 * reversal
                if vs[IX] > self.guard_speed and urge[IX] > 0. or slip > self.side_pull:
                    reach = self.step_reach
                lead[IX] = np.clip(lead[IX], -self.back, reach)
                if self.interception is not None:
                    # A planted foot has to carry the lateral slip and
                    # the pelvis turn as well as the fore-aft push-off.
                    turn = abs(angle_ref - yaw)
                    cross = max(abs(vs[IY]), slip)
                    risk = np.clip((cross - .31) * 2.55, REST, FULL)
                    penalty = 0.132 * risk + 0.097 * np.clip((turn - .28) * 2.3, REST, FULL)
                    penalty += 0.051 * np.clip((abs(lead[IY]) - .135) * 11., REST, FULL)
                    lead[IX] = min(lead[IX] + .041 * brake, max(0.12, reach - penalty + .043 * brake))
                    lead[IX] = max(lead[IX], -self.back + 0.3 * penalty)
                    # A low pelvis leaves less trailing reach at the ankle.
                    reserve = np.clip(0.193 + 1.9 * (pos[IZ] - 0.644), .13, .31)
                    lead[IX] = max(lead[IX], -reserve - .72 * across[IX] + .02)
                # Limit the radius of a diagonal plant as well as the stride.
                hip = s * .066 * frame[:, IY]
                offset = frame @ lead + .85 * c[:PLANAR] - hip
                goal = center + hip - .85 * c[:PLANAR] + limit(offset, self.plant_span + .045 * brake)
                if tau >= T + tf - 1e-6 or (not num and not phase):
                    self.goal[k] = goal
                else:
                    self.goal[k] += self.smooth * min(UNIT, tau / .08) * limit(goal - self.goal[k], self.max_adjust)
                h = max(tau - self.timing, self.settle)
                drift = self.goal[k] - world[k, :PLANAR]
                axy = (6 * drift / h - FOUR * stepvel[:PLANAR]) / h
                # Start reducing swing velocity while there is still room to land.
                braking_factor = np.clip(urge[IX] * np.sign(vs[IX]) * .65, 0., 1.)
                # Project the next swing velocity into the set that can
                # stop before landing and before the hip runs out of reach.
                planned = stepvel[:PLANAR] + DT * axy
                planned = limit(planned, min(self.swing_max, max(.65, self.brake_max * (tau - self.timing))))
                if tau < .145:
                    relative = planned - vel
                    offset = ft[k, :PLANAR] - c[:PLANAR] - s * .073 * frame[:, IY]
                    offset += (stepvel[:PLANAR] - vel) * HALF_DT
                    along_path = offset @ relative / max(.01, norm(relative))
                    margin = np.sqrt(max(.001, (self.leg_span + .043 * brake)**2 - offset @ offset + along_path**2)) - along_path
                    speed_limit = np.sqrt(2 * self.radial_brake * max(.002, margin))
                    planned = vel + limit(relative, speed_limit)
                if k == i and tau < .09:
                    # A trailing leg that remains dorsiflexed late in the
                    # swing can overshoot the landing target as the knee opens.
                    idx = NLEG * k
                    if (tau > .067 and vel[IY] < 1.15 and drift[IY] > 0.265 and
                        q[idx + ANKLE_PITCH] < -0.802 and q[idx] > -0.578 and dq[idx] < -6.9):
                        self.slip_end = step + int(round(tau / DT))
                    if step < self.slip_end:
                        planned[IY] = min(planned[IY], .32 + 52. * (tau - DT))
                axy = (planned - stepvel[:PLANAR]) / DT
                duration = T + tf
                x, freqz = TAU * (UNIT - (tau - (self.kick_shift if not num else self.zphase)) / duration), TAU / duration
                z, zd = self.lift * (UNIT - np.cos(x)), self.lift * freqz * np.sin(x)
                zdd = self.lift * freqz**SQUARE * np.cos(x)
                z += self.zoffset + self.pitch_radius * abs(r[feet[k], IZ, IX]) + self.roll_radius * abs(r[feet[k], IZ, IY])
                z -= 0.047 * sink * np.clip((.18 - tau) * 9., REST, FULL)
                az = zdd + 1400 * (z - world[k, IZ]) + 52 * (zd - stepvel[IZ])
                # On a fast forward run the trailing foot may scuff
                # and land too far back to brake. Lift it and prioritize
                # its forward acceleration only for a late braking step.
                carry = REST
                if (self.hit < .38 and vel[IY] > 1.35
                    and (pos[IZ] < .633 or vel[IY] > 2.12) and cmd[IY] < .68):
                    distance = drift[IY] - 2.43 * tau
                    carry = np.clip((vel[IY] - 1.21) * 3.8, REST, FULL)
                    carry *= np.clip((distance - .23) * 8., REST, FULL)
                    axy[IY] += 42. * carry
                    az += .035 * 1400 * carry * np.clip((tau - .038) * 17, REST, FULL)
                fdd[k, :DIM] = bounded(np.r_[axy, az], 195)
                wc[k] = [self.swing_weight, self.swing_weight, self.zweight, .027, .027, .055]
                fast_reverse = np.clip((-along - .54) * DOUBLE, REST, FULL)
                # A trailing swing foot needs extra pitch control to avoid a toe scuff.
                pitch = self.weight_brake * braking_factor + self.weight_toe * fast_reverse
                wc[k, DIM:DIM + PLANAR] += pitch * frame[:, IY]**SQUARE
                wc[k, IY] += .33 * carry + .168 * brake
                fw[k] = 6
            else:
                fdd[k, :DIM] = -18 * stepvel
                fdd[k, IZ] -= np.clip(self.foot_drop * (pos[IZ] + dz[k] + .004), 0, 16)
                wc[k] = [DOUBLE] * DIM + [.016, .016, .035]
                ff[k, IZ] = 337 * self.grip.scale * contact[k] * (UNIT + acc / GRAVITY)
                brake = np.clip((along - .98) * 2.2, REST, FULL) * np.clip(((vel - cmd) @ local)[IX], REST, FULL)
                # Use more of the sole pressure range on a strong push-off.
                push = np.clip((abs(along - xy[IX]) - .46) * 1.3, REST, FULL) * (FULL - launching)
                # Load the forefoot at the start of the reversal, when
                # the body is still carrying momentum away from center.
                braking = np.clip((.23 - self.hit) * 5., REST, FULL)
                push *= braking * np.clip((self.hit + .66) * FOUR, REST, FULL)
                cop = local @ bounded(
                    (vel - cmd) @ local * (self.force_gain + 0.036 * push),
                    np.array([self.sole + .009 * brake + 0.012 * push, .021]),
                )
                ff[k, DIM:DIM + PLANAR] = np.array([cop[IY], -cop[IX]]) * ff[k, IZ]
                fw[k] = [.009, .009, .011, self.force_cost, self.toe_press + .18 * brake + 0.18 * push, .11]
                press = fw[k, DIM:DIM + PLANAR]
                press += self.twist * ((local**SQUARE) @ press - press)
        # Solve weighted inverse dynamics over accelerations and both sole wrenches.
        Fmat = np.pad(F.reshape(LAST, NV), (NO_PAD, (ZERO, NFEET * WRENCH)))
        A = np.vstack((D[:BASE], G[:BASE], G[UPPER:NV], Fmat, G[NV:], G[BASE:UPPER]))
        leg_yaw = np.tile(np.eye(NLEG)[HIP_YAW], NFEET) * (-350 * q[:WAIST] - LEG_KD * dq[:WAIST])
        b = np.r_[-g[:BASE], des, ddq[WAIST:], (fdd - fd).ravel(), ff.ravel(), leg_yaw]
        weights = np.r_[
            np.ones(BASE) * FOUR, .42, .42, 1.3 + min(2.1, self.rescue * max(0, deficit - .02)), .42, .42, .275,
            *pair(self.waist_weight), .225 + .48 * impact**2 + turn_gain, np.full(NARM, .038), np.full(NARM, .17),
            wc.ravel(), fw.ravel(), np.tile([.009, .009, .031, .007, .003, .003], NFEET),
        ]
        A *= weights[:, None]
        b *= weights
        H, rhs = A.T @ A, A.T @ b
        # Encourage smooth changes in swing-leg motion and the counter-swing.
        H[BASE:UPPER, BASE:UPPER].flat[::WAIST + UNIT] += np.tile(np.square([0.012, 0.012, 0.015, 0.015, 0.014, 0.013]), NFEET)
        arm = slice(UPPER + NTORSO, BASE + RARM)
        H[arm, arm].flat[::NARM + UNIT] += 0.084**SQUARE
        rhs[arm] += 0.084**SQUARE * (95 * (self.rest[LARM:RARM] - q[LARM:RARM]) - 16 * dq[LARM:RARM])
        effort = D[BASE:]
        H += 0.022**SQUARE * (effort.T @ effort)
        rhs -= 0.022**SQUARE * (effort.T @ g[BASE:])
        # Hold a margin at the trunk limits while the feet reverse under the swing.
        bend = q[WAIST + UNIT:LARM]
        bend_rate = dq[WAIST + UNIT:LARM]
        preview = bend + self.bend_preview * bend_rate
        excess = preview - bounded(preview, self.bend_margin + 0.06 * self.edge_reach)
        for idx in range(PLANAR):
            if excess[idx] != ZERO:
                row = UPPER + UNIT + idx
                weight = self.bend_weight**SQUARE
                H[row, row] += weight
                rhs[row] += weight * (-self.bend_gain * excess[idx] - self.bend_kd * bend_rate[idx])
        # Slow the free wrist and the loaded racket before the mechanical stop.
        wrist = np.array([RARM - 2, RARM - 1, NJOINT - 2, NJOINT - 1])
        rate = dq[wrist]
        preview = q[wrist] + .060 * rate
        excess = preview - bounded(preview, 1.54)
        if np.any(excess):
            ids = BASE + wrist
            weight = np.where(abs(excess) > 0, .09, 0.)
            H[ids, ids] += weight
            rhs[ids] += weight * (-690 * excess - 12 * rate)
        ankles = np.array([ANKLE_PITCH, NLEG + ANKLE_PITCH])
        speed = dq[ankles]
        excess = np.minimum(0, q[ankles] + .045 * speed + .875)
        if np.any(excess):
            ids = BASE + ankles
            weight = np.where(excess < 0, .018, 0.)
            H[ids, ids] += weight
            rhs[ids] += weight * (-870 * excess - 10 * speed)
        # During the last few samples prioritize impact speed and racket face tilt.
        if REST < self.hit < self.eye and self.point is not None:
            h, ext = self.hit, self.point - pos
            rel = ext - h * self.v
            if 0.22 < abs(rel[IY]) < 1.16 and (-0.32) < rel[IX] < 0.68:
                B, y, tangent, J, u = strike(self.normal, ext, h, self.normal @ self.racket_velocity, self.v, STRIKE_OFFSET, self)
                gate = np.clip((self.eye - h) * 16, REST, FULL) * np.clip((h - .016) * 24, REST, FULL)
                run = self.hunt * gate
                # Lead an edge impact back to the sweet spot while
                # the wrist can still steer the crossing point.
                off = np.clip((norm(tangent) - .054) * 8., REST, FULL)
                low = np.clip((.614 - self.point[IZ]) * 5., REST, FULL)
                protect = (.64 + .36 * low) * off
                run *= FULL + .69 * protect
                H[:NV, :NV] += run**SQUARE * (J.T @ J)
                rhs[:NV] += run**SQUARE * (J.T @ u)
                yaw_gain, pitch_gain = (self.yaw_strength, self.pitch_strength)
                weight = np.array([self.head_speed, yaw_gain, pitch_gain]) * np.clip(
                    (self.feedback_window - self.hit) / (DOUBLE * DT), REST, FULL
                )
                if rel[IY] > REST and (rel[IZ] < -.07 or self.normal[IY] < -.24):
                    ramp = np.clip((0.184 - self.hit) * 20, REST, FULL)
                    weight = np.maximum(weight, np.array([0.13, 0.12, 0.75]) * ramp)
                # Correct tilt earlier on the low backhand, while the wrist servos have reserve.
                if REST < rel[IY] < .77 and rel[IZ] < -.13 and self.normal[IY] < -.14 and self.balance_velocity[IY] < .52:
                    ramp = np.clip((0.183 - self.hit) * 24, REST, FULL)
                    weight = np.maximum(weight, np.array([0.12, 0.082, 0.74]) * ramp)
                if self.flight_duration > 1.274:
                    ramp = np.clip((0.093 - self.hit) * 30.0, REST, FULL)
                    weight[IX] = max(weight[IX], 0.625 * ramp)
                    ahead = np.clip((0.103 - self.hit) * 36.0, REST, FULL)
                    weight[IZ] = max(weight[IZ], 0.96 * ahead)
                    weight[IY] = max(weight[IY], 0.23 * ahead)
                ramp = np.clip((.12 - self.hit) * 21., REST, FULL)
                weight = np.maximum(weight, np.array([.27, .22, .77]) * ramp)
                target = REST
                if rel[IY] > REST and rel[IZ] < -.104:
                    target = np.clip((-.104 - rel[IZ]) * 7, REST, FULL) * np.clip((rel[IY] - .57) * 6, REST, FULL)
                if rel[IY] > .54 and rel[IZ] < -.23:
                    stress = np.clip((-.23 - rel[IZ]) * 8, REST, FULL)
                    weight[IX] *= FULL + 0.08 * stress
                    weight[IZ] *= FULL + 0.12 * stress
                weight *= np.clip(UNIT + STRIKE_OFFSET + 0.42 * target - STRIKE_OFFSET * np.linalg.norm(tangent) / 0.15, 0.12, FULL)
                weight[IX] *= FULL - .20 * protect
                weight[IY] *= FULL - .36 * protect
                H[:NV, :NV] += B.T @ (weight[:, None] ** SQUARE * B)
                rhs[:NV] += B.T @ (weight**SQUARE * y)
        # Limit yaw impulse while the racket accelerates. Track angular momentum
        # around the COM, with the left arm free to counterbalance the stroke.
        m = M[DIM + IZ] - c[IX] * M[IY] + c[IY] * M[IX]
        mg = g[DIM + IZ] - c[IX] * g[IY] + c[IY] * g[IX]
        self.reference_momentum += OBSERVER_GAIN * (m[BASE + ARM] @ av - self.reference_momentum)
        self.momentum += OBSERVER_GAIN * (L[IZ] - self.momentum)
        turn = bounded(self.yaw_ref - yaw, .8) * self.yaw_drive
        moment_target = bounded(.8 * (m[BASE + ARM] @ aa) - 15 * (self.momentum - self.reference_momentum) + 50 * turn, 16) - mg
        H[:NV, :NV] += np.outer(m, m) * .07
        rhs[:NV] += m * moment_target * .07
        dd = np.linalg.solve(H, rhs)
        # Add penalties for active friction and actuator constraints.
        block = slice(NV + WRENCH * j, NV + WRENCH * (j + UNIT))
        C, upper = self.cone
        rot2 = I.copy()
        rot2[:PLANAR, :PLANAR] = r[feet[j], :PLANAR, :PLANAR]
        cone = (C.reshape(LAST, DIM) @ rot2.T).reshape(LAST, WRENCH)
        lo = np.minimum(np.maximum(-self.lim, self.kp * (self.lo - q) - self.kd * dq), ZERO)
        hi = np.maximum(np.minimum(self.lim, self.kp * (self.hi - q) - self.kd * dq), ZERO)
        knees = np.array([KNEE, KNEE + NLEG])
        # Penalize predicted accelerations into an ankle stop. A saturated
        # roll servo cannot maintain a level plant during torso uncoiling.
        ankles = np.array([ANKLE_PITCH, ANKLE_ROLL, NLEG + ANKLE_PITCH, NLEG + ANKLE_ROLL])
        lower = 1180 * (self.lo[ankles] + .021 - q[ankles]) - 48 * dq[ankles]
        upper_ankle = 1180 * (self.hi[ankles] - .021 - q[ankles]) - 48 * dq[ankles]
        # Limit the free arm's momentum so it can return smoothly after a
        # fast backhand. Keep the elbow clear as the waist unwinds.
        free = np.arange(LARM, RARM)
        speeds = np.array([12.0] * FOUR + [9.0] * DIM)
        low = np.maximum(710 * (self.lo[free] + .2 - q[free]) - 38 * dq[free], (-speeds - dq[free]) * 33.)
        low[ROLL] = max(low[ROLL], 690 * (-0.12 - q[LARM + ROLL]) - 36 * dq[LARM + ROLL])
        high = np.minimum(710 * (self.hi[free] - .2 - q[free]) - 38 * dq[free], (speeds - dq[free]) * 33.)
        for _ in range(FOUR):
            torque = (D @ dd + g)[BASE:]
            limits = np.clip(torque, lo, hi)
            sat, active = abs(torque - limits) > QUARTER, cone @ dd[block] - upper > 0.45

            # Bound extension rate before the stance knee reaches its stop.
            knee_acc = (self.knee_bound + self.knee_margin * np.clip(-dq[knees] / 9., 0., 1.) - q[knees]) * 680 - 43 * dq[knees]
            fix = dd[BASE + knees] < knee_acc
            if fix.any():
                ids = BASE + knees[fix]
                H[ids, ids] += self.knee_w**SQUARE
                rhs[ids] += self.knee_w**SQUARE * knee_acc[fix]
            angular = dd[BASE + ankles]
            needed = np.clip(angular, lower, upper_ankle)
            stops = abs(angular - needed) > 5
            if stops.any():
                ids = BASE + ankles[stops]
                H[ids, ids] += .015
                rhs[ids] += .015 * needed[stops]
            linear = dd[BASE + free]
            desired = np.clip(linear, low, high)
            guard = abs(linear - desired) > 4.
            if guard.any():
                ids = BASE + free[guard]
                H[ids, ids] += 0.02
                rhs[ids] += 0.02 * desired[guard]
            if not flying and active.any():
                E = cone[active]
                H[block, block] += E.T @ E
                rhs[block] += E.T @ upper[active]
            elif not sat.any() and not fix.any() and not stops.any() and not guard.any():
                break
            H += D[BASE:][sat].T @ D[BASE:][sat] * self.torque_cost
            rhs += D[BASE:][sat].T @ (limits - g[BASE:])[sat] * self.torque_cost
            dd = np.linalg.solve(H, rhs)
        tor = (D @ dd + g)[BASE:]
        # A missed heel strike leaves the support knee unloaded. Scale
        # out the reaction torque until the moving sole can bear weight.
        if not flying and launching <= REST:
            foot_speed = self.v + fv[j]
            gap = pos[IZ] + dz[j] + .016 * foot_speed[IZ]
            unloaded = np.clip((gap - .004) * 115, REST, FULL)
            extension = np.clip((-tor[NLEG * j + KNEE] - 56.) * .02, REST, FULL)
            relief = unloaded * extension
            if relief > REST:
                tor += 0.68 * relief * (F[j, :, BASE:].T @ dd[block])
        # Invert the PD servo at the midpoint of the next control period.
        vel2 = dq + HALF_DT * dd[BASE:NV]
        act = q + HALF_DT * vel2 + (tor + self.kd * vel2 + 0.19 * np.tanh(TRIPLE * vel2) + 0.05 * vel2) / self.kp
        # Brake the counter-swing if the free hand is on a collision course with the hip.
        if dq[LARM] > 6.0 and q[LARM + ROLL] < -.2 and q[LARM] < ZERO:
            pts, rot_next, _ = kin(q + 0.035 * dq, I)
            gap = pts[RARM] + rot_next[RARM] @ (DM * X) - pts[HIP_YAW + UNIT]
            if norm(gap) < 0.09:
                act[LARM] = min(act[LARM], q[LARM] - 0.3)
        act[:WAIST] -= self.damping * np.tile([HIP_DAMPING, 0.011, 0.03, 0.002, 0.007, 0.025], NFEET) * dq[:WAIST]
        act[NLEG * i + HIP_ROLL] += HIP_DAMPING * dq[NLEG * i + HIP_ROLL]

        # An early forefoot landing can trap a flexed ankle before
        # support exchange. Unload it with a small hip and knee flexion.
        for base in (ZERO, NLEG):
            idx = base + ANKLE_PITCH
            ankle = obs["joint_pos"][idx]
            if ankle < -.70 and dq[idx] < -5.5:
                overload = np.clip((-.957 - ankle - .030 * dq[idx]) * 9., REST, FULL)
                act[idx] = max(act[idx], self.lo[idx] + .48 * overload)
            if ankle < -.982:
                forecast = ankle + .019 * min(REST, dq[idx])
                load = min(FULL, 32. * (-.981 - forecast))
                act[idx] = max(act[idx], ankle + .73 * load)
                act[base + KNEE] += .12 * load
                act[base + HIP_PITCH] -= .18 * load
        # Lift the counterbalancing arm if a collision spins the
        # wrist towards a mechanical stop faster than the WBC can brake.
        for joint in (RARM - UNIT, RARM - DOUBLE):
            rate = dq[joint]
            if abs(rate) > 14. and abs(q[joint] + .041 * rate) > 1.24:
                idx = LARM + ROLL
                act[idx] = max(act[idx], q[idx] + .29)
        if self.point is not None and -.007 < self.hit < self.correction_window:
            act = contact_servo(self, q, R, pos, dd, tor, act, None if flying else j)

        # Propagate the observer with the net solved ground reaction.
        wrench = dd[NV:].reshape(NFEET, WRENCH)
        force = wrench[:, :DIM]
        hdot = (np.cross(ft - c, force) + wrench[:, DIM:]).sum(axis=0)
        azmp = (force[:, :PLANAR].sum(axis=0) + np.array([hdot[IY], -hdot[IX]]) / .63) / self.grip.m.sum()
        self.predicted_accel = (UNIT - self.blend) * 16 * (c[:PLANAR] - contact @ ft[:, :PLANAR]) + self.blend * azmp
        self.vz += DT * ((M[IZ] @ dd[:NV] + g[IZ]) / self.grip.m.sum() - GRAVITY)
        self.grip.update(self, obs, dq, Om, M, g, F, pos[IZ] + dz)
        return act


class Ball:
    """Estimate quadratic drag in flight and refine rebound with a seven-state EKF."""

    gravity = np.array([ZERO, ZERO, -GRAVITY])

    def __init__(self):
        self.launch = self.bounce = -np.inf
        self.times, self.points = [], []
        self.prior = self.k = HALF * sum(DRAG_RANGE)
        self.weight = FULL
        self.velocity = None
        self.last, self.active = None, False
        self.impulse_error = REST
        self.impulse_weight = 2.15
        self.recent = None
        self.measured = True
        self.court = np.array([.870, .775])
        self.cov = np.array([[.000246, .00043], [.00043, .00084]])
        self.spin = .33
        self.backspin = REST
        self.bounced = False

    def update(self, obs):
        """Track each incoming flight from consecutive time-stamped ball positions."""
        p, t = obs["ball_pos"], obs["time"] - 0.0205
        self.target = np.asarray(obs["return_target_xy"], dtype=np.float64)[:PLANAR].copy()
        prev = self.last
        if prev is None or p[IX] == prev[LAST][IX]:
            self.last = prev or (t, p)
            return self.active
        before, old = prev
        self.last = (t, p)
        dt_obs = t - before
        if dt_obs <= 1e-6:
            return self.active
        if not self.active:
            delta = (p - old) / dt_obs
            if old[IX] > 0.2 and delta[IX] < -1.5 and delta @ delta < 22.0 ** 2:
                self.launch = before - DT
                self.bounce = self.launch + FULL
                self.times, self.points = [before], [old]
                self.prior = self.k
                self.recent = None
                self.measured = False
                self.bounced = False
            else:
                return False
        if t < self.bounce:
            if len(self.times) == MIN_SAMPLES:
                start, middle = self.times
                guess = self.points[FIRST] + (p - self.points[FIRST]) * ((middle - start) / max(t - start, 1e-6))
                if np.max(np.abs(guess - old)) > FOUR * CM:
                    self.launch += middle - start
                    self.times, self.points = [middle], [old]
            elif len(self.times) > MIN_SAMPLES and np.linalg.norm(p - old) / dt_obs > 32.0:
                self.active = False
                return False
            self.times.append(t)
            self.points.append(p)
            self._fit(t)
            self.active = True
        elif t > self.bounce + REBOUND_WINDOW or p[IX] > old[IX]:
            self.active = False
        elif self.active:
            return self._correct(t - self.bounce, p)
        return self.active

    def calibrate(self, contact, normal, command):
        """Online racket-ball normal impulse calibration across rallies/serves."""
        if self.measured or self.last is None:
            return
        t, p = self.last
        h = t - contact
        if .046 < h < .102:
            if self.recent is None:
                self.recent = (h, p)
        elif .216 < h < .28 and self.recent is not None:
            self.measured = True
            start, old = self.recent
            if p[IX] < old[IX] + .68:
                return
            mean = (p - old) / (h - start)
            middle = HALF * (h + start)
            outgoing = mean * (FULL + self.k * norm(mean) * middle) - self.gravity * middle
            incoming = self.predict(contact)[UNIT]
            effective = (outgoing - incoming) @ normal / 1.55 + incoming @ normal
            residual = effective - command @ normal + 0.212
            if abs(residual) < 1.16:
                self.impulse_weight += FULL
                self.impulse_error += bounded(residual - self.impulse_error, .73) / self.impulse_weight

    def _correct(self, age, point):
        """7-state post-bounce EKF refining bounce point, court restitution, and tangential damping."""
        predicted, _ = self._fly(self.position, self.rebound, age)
        residual = point - predicted
        if np.linalg.norm(residual) > .055:
            self.active = False
            return False
        if not self.bounced:
            self.bounced = True
            self.weight += self.information
            self.estimate = np.diag([6e-6, 6e-6, 8e-6, ZERO, ZERO, 1.7e-5, .000357])
            self.estimate[3:5, 3:5] = self.cov
            self.estimate[5, 5] += 0.00068 * self.backspin
            self.estimate[5, 6] = self.estimate[6, 5] = .000053
        if age < .004:
            return True
        H = np.eye(3, 7)
        h = age / (FULL + self.k * age * np.linalg.norm(self.rebound))
        H[:2, 3] = H[:2, 5] = h * self.incoming[:2]
        H[:2, 3] *= FULL + self.backspin
        H[2, 4] = H[2, 6] = -h * self.incoming[2]
        H[2, 4] += .062
        product = H @ self.estimate
        gain = np.linalg.solve(product @ H.T + .000075 * I, product).T
        self.estimate -= gain @ product
        change = gain @ residual
        self.cov = self.estimate[3:5, 3:5]
        self.court = np.clip(self.court + change[3:5], [0.72, 0.65], [0.96, 0.88])
        self.position += change[:3]
        self.position[IZ] += .062 * change[4]
        horizontal, vertical = change[3:5] + change[5:]
        horizontal += self.backspin * change[3]
        self.rebound = self.rebound + self.incoming * [horizontal, horizontal, -vertical]
        ratio = self.incoming[IX] / (max(abs(self.rebound[IX]), HALF) * np.sign(self.rebound[IX]))
        self.spin = 2.36 * (ratio - FULL) - 0.9 * ratio * self.backspin
        return True

    def _fit(self, now):
        """Fit drag and velocity, then propagate the flight to the bounce."""
        t, p = np.array(self.times) - now, np.array(self.points)
        delta, dt = np.diff(p, axis=ROWS), np.diff(t)
        loss = delta * (np.linalg.norm(delta, axis=COLS) / dt)[:, None]
        accum, drag = np.cumsum(loss, axis=ROWS), np.zeros_like(p)
        drag[UNIT:] = np.cumsum((accum - loss / DOUBLE) * dt[:, None], axis=ROWS)
        p -= np.outer(t * t / DOUBLE, self.gravity)
        centered = t - t.mean()
        denom = max(float(centered @ centered), 1e-8)
        slope = centered / denom
        curvature = drag - drag.mean(axis=ROWS) - np.outer(centered, slope @ drag)
        self.information = float(np.sum(curvature * curvature))
        k = (self.prior * self.weight - float(np.sum(curvature * p))) / (self.weight + self.information)
        self.k = float(np.clip(k, *DRAG_RANGE))
        p += self.k * drag
        v = slope @ p
        center = p.mean(axis=ROWS)
        if len(t) >= 12:
            scale = np.sqrt(.000075 / denom)
            deviations = np.linspace(-2.5, 2.5, 15)[:, None, None] * scale
            error = p - center - np.outer(centered, v) - deviations * centered[:, None]
            hi, lo = error.min(axis=UNIT), error.max(axis=UNIT)
            width = np.maximum(.03045 + hi - lo, REST)
            width /= np.maximum(width.sum(axis=ZERO), .0001)
            center += HALF * (width * (hi + lo)).sum(axis=ZERO)
            v += (width * deviations[:, ZERO]).sum(axis=ZERO)
        pos = center - t.mean() * v - self.k * drag[LAST]
        v -= self.k * accum[LAST]
        z, vz = max(MM, pos[IZ] - BALL_RADIUS), v[IZ]
        delay = (vz + np.sqrt(vz * vz + DOUBLE * GRAVITY * z)) / GRAVITY
        for _ in range(SOLVE_STEPS):
            landing, speed = self._fly(pos, v, delay)
            delay -= (landing[IZ] - BALL_RADIUS) / min(speed[IZ], -0.25)
        self.bounce = now + delay
        if now - self.launch < .186:
            # Condition the initial two to eight observations on an in-bounds
            # bounce. Propagate velocity uncertainty into both horizontal
            # axes through the common uncertainty in time of flight.
            variance = .000075 / denom
            flight = self.bounce - self.launch
            elapsed = max(TIME_EPS, delay - t.mean())
            span = elapsed / (FULL + self.k * elapsed * norm(v))
            pitch = span / max(-speed[IZ], 1.)
            jac = np.array([[span, pitch * speed[IX]], [ZERO, pitch]])
            noise = variance * (jac @ jac.T)
            # At long range the depth and time of flight have strongly
            # correlated errors. Use net clearance to estimate their prior
            # covariance before applying the quadratic-drag observations.
            x, _, z = self.points[FIRST]
            depth = np.clip(3.08 + .6 * (.87 - z), 2., 4.)
            f = np.clip(x / (x + depth), .2, .8)
            height = 1.423 + .64 * max(REST, 1.16 - z)
            lift = max(.4, height - z * (FULL - f))
            duration = np.sqrt(DOUBLE * lift / (GRAVITY * f * (FULL - f)))
            slope = HALF * duration * f / (x + depth) * (z / lift + (DOUBLE * f - FULL) / (f * (FULL - f)))
            prior = .50 * np.array([[FULL, slope], [slope, slope * slope + .012]])
            residual = np.array([-depth - landing[IX], duration - flight])
            dx, dtb = noise @ np.linalg.solve(prior + noise, residual)
            self.bounce += dtb
            landing[IX] += dx
            landing[IY] += speed[IY] * dtb
        horizontal, cor = self.court
        landing += .00022 * speed
        landing[IZ] = .01715 + .0033 * (speed[IZ] + 5.5) + .062 * (cor - .775)
        # A steep launch carries backspin from the upward brush of
        # the racket. The tangential impulse at the bounce scales with
        # surface slip, which is translation plus rim speed.
        launch_slope = (GRAVITY * (self.bounce - self.launch) + speed[IZ]) / max(FULL, norm(speed[:PLANAR]))
        brush = np.clip((launch_slope - 0.73) / 0.29, REST, FULL)
        self.backspin = 0.25 * brush
        horizontal -= self.backspin * (FULL - horizontal)
        self.position, self.incoming = landing, speed
        self.velocity = self.rebound = speed * [horizontal, horizontal, -cor]
        self.spin = (2.36 * (FULL - horizontal) - 0.9 * self.backspin) / horizontal
        self.bounced = False

    def _fly(self, p, v, t):
        g = self.gravity * t
        u = self.k * t * np.linalg.norm(v + g / TRIPLE)
        f = np.log1p(u) / u if u else FULL
        return (
            p + t * (f * v + g * (HALF - u / FACTORIAL_3 + u * u / EIGHT)),
            (v + (HALF * u + FULL) * g) / (FULL + u),
        )

    def predict(self, t):
        return self._fly(self.position, self.rebound, t - self.bounce)

    def aim(self, t, hip):
        """Solve for the return velocity, then the racket position, face and impulse."""
        p, v = self.predict(t)
        x, y = float(self.target[IX]), float(self.target[IY])
        # Let softer balls take a longer, higher arc. Leave additional
        # margin for depth error on these more oblique racket impulses.
        loft = np.clip((7.25 + v[IX]) / 2.35, REST, FULL)
        # Lead the crossing point by the lateral velocity of the pelvis,
        # with greater margin on long, high-arc diagonals.
        remaining = t - self.last[FIRST] - DT
        transfer = np.clip((.42 - remaining) * 3.6, REST, FULL)
        carry = bounded(self.walk.balance_velocity[IY], 1.55)
        drift = .17 * transfer * carry
        # A running player reaches farther with the elbow extended, but
        # the wrist has less counter-yaw available to cancel lateral travel.
        side = np.sign(p[IY])
        reach = side * (p[IY] - hip - min(remaining, .31) * carry)
        extension = np.clip((reach - .74) * 5., REST, FULL)
        drift += 0.068 * transfer * extension * side
        # Shape deep diagonals on the high arc while keeping shallow shots
        # close to the requested return. Use the incident ascent to gauge
        # how much vertical momentum the contact can redirect.
        rise = np.clip((v[IZ] + .12 * self.spin * v[IX] - .55) * HALF, REST, FULL)
        margin = 0.15 + 0.85 * loft * (0.31 + 0.69 * rise)
        aim_x = x + 0.46 * margin * (3.19 - x) - .08 * max(REST, x - 3.94)
        cross = np.tanh(y * (1.31 + 2.11 * y * y))
        aim_y = y + margin**SQUARE * (0.115 * p[IY] - 0.87 * y + 1.395 * cross)
        aim_y -= 0.108 * side + drift
        # Preserve a sideline margin for a running strike. If carry
        # and the intended angle agree, allow for both the flight and
        # the lateral motion during the first part of the rebound.
        spread = y + .12 * (y - p[IY]) + 0.12 * bounded(v[IY], 1.75)
        edge = spread - bounded(spread, 1.63)
        aim_y -= 0.63 * (FULL - 0.8 * margin) * edge
        aim_x -= 0.34 * (FULL - .55 * margin) * max(REST, x - 3.78)
        gap = np.array([aim_x, aim_y, 0.04], dtype=np.float64) - p
        u_est = self.k * np.linalg.norm(gap)
        f = -p[IX] / max(gap[IX], 0.5)
        ray = p[IZ] + f * gap[IZ]
        lift = HALF * GRAVITY * f * (UNIT - f) * (UNIT + u_est * (DOUBLE * f - UNIT) / TRIPLE)
        clearance = 1.16 + 0.08 * np.clip((0.36 - p[IZ]) * 5.0, REST, FULL)
        dt_min = float(np.sqrt(max(0.24, (clearance - ray) / max(0.10, lift))))
        drive_time = float(np.clip(dt_min + .1, .78, 1.02))
        # Limit face inclination at impact. Equate the vertical and
        # longitudinal components of the slip-corrected impulse at the
        # maximum tilt, using a first-order correction for quadratic drag.
        u = u_est
        angle = 0.31
        pitch = .88 * (v[IZ] - angle * v[IX]) - .12 * self.spin * v[IX]
        distance = max(REST, angle * gap[IX] - gap[IZ]) * (FULL + HALF * u)
        gravity = GRAVITY * (FULL + u / 6.)
        arc = (pitch + np.sqrt(pitch**SQUARE + DOUBLE * gravity * distance)) / gravity
        desired = drive_time + (0.53 + 0.47 * loft) * (1.255 - drive_time)
        dt = desired + 0.83 * (np.clip(arc, drive_time, desired) - desired)
        outgoing = (gap / dt - dt * self.gravity * (HALF - u / FACTORIAL_3 + u * u / 24.0)) * (
            FULL + u / DOUBLE + u * u / FACTORIAL_3
        )
        self.walk.ball_point, self.walk.goal_ball = p, outgoing
        delta, slip = outgoing - v, v.copy()
        slip[IZ] += self.spin * v[IX]
        direction = delta + 0.12 * slip
        normal = direction / np.linalg.norm(direction)
        speed = (delta @ normal) / 1.55 + v @ normal
        late = np.clip((t - self.launch - EARLY_CONTACT) * REACH_SLOPE, REST, FULL)
        normal[IY] += 0.019 * side
        normal[IZ] += 0.009 - 0.005 * side - 0.006 * (v[IX] + REACH_SLOPE) + 0.006 * late
        speed += 0.12 - 0.83 * self.impulse_error
        normal /= np.linalg.norm(normal)
        return p - (BALL_RADIUS + HALF * CM) * normal, normal, speed * normal


class Policy:
    """Coordinate interception, target aiming and recovery from the observed ball flight."""

    boost_x = 1.06
    boost_y = 2.04
    # Nominal stroke horizon measured from the incoming flight.
    swing_horizon = 1.17
    damping_swing = .24
    final_swing = .71
    push_y = .016
    long_x = -3.43
    deep_x = -5.04
    prefer_x = .14
    deep_time = 0.148
    max_lead = .212

    chase_corner = (2.52, .27, .045)
    sprint_corner = (2.89, .32, .10)
    burst_corner = (3.23, .36, .10)
    running_reach = np.array([.035, .084, .014, REST, .47, .045, .026])
    diagonal_reach = np.array([.053, .067, REST, .054, .68, .11, REST])
    dash_limit = 1.45
    corner_when = .165
    corner_low = .04
    corner_high = .50
    corner_rate = 1.48
    corner_tilt = .31
    corner_front = .88
    corner_deep = -.32
    corner_speed = .79
    corner_trim = .025

    deep_slip = .74
    reach_error = .36
    safe_zone = 1.25
    gain_return = 4.6
    lag_return = 0.21
    return_floor = 1.93
    gain_depth = 5.45
    delay_depth = 0.23

    guard = .063
    aggressive = 2.46
    run_x = 1.24
    run_y = 2.42
    force_back = .03
    toe_reach = .39

    back_dead = 0.138
    arrival = np.array([.18, .09])
    weight = np.array([.16, .2])
    accel = np.array([1.8, 2.56])
    track_gain = np.array([2.72, 2.45])
    max_burst = 1.82
    xspeed = 0.9
    xreturn = 1.22
    home = np.array([-4.31, -0.035])

    travel = np.array([4.3, 5.3])
    braking = np.array([.19, .075])
    max_speed = 1.98
    strike_delay = .144
    fore, back = (.218, .62), (.288, .582)
    reach_down = .37
    follow_gain = .5
    prepare = .155
    reach_shift = .092
    early_limit = .17
    anticipation = .88

    def reset(self, obs, task_info):
        self.walk, self.arm, self.ball = Walker(obs, task_info), Arm(task_info), Ball()
        self.hit, self.launch = -FULL, -DOUBLE
        self.recovery_pos = self.home.copy()
        self.strike_point = self.normal = self.racket_velocity = None
        self.v = np.zeros(DIM)
        self.chase, self.side = False, UNIT
        self.queued = np.zeros(PLANAR)
        self.corner = False
        self.push = False
        self.drive = self.chase_corner
        self.clear_ball = False

    delays = np.linspace(.047, .316, 19)

    def intercept(self, now, pos, vel, balance, p, v, dx, shift):
        """Choose a post-bounce impact time and interpolate around the least costly sample."""
        b = self.ball
        delay = self.delays
        if b.position[IX] > -2.28 and now - b.launch > 0.187:
            late = min(0.46, 1.45 * max(b.rebound[IZ], 1.5) / GRAVITY)
            delay = np.linspace(.05, max(.316, late), 28)
        times = b.bounce + delay
        horizon = np.maximum(times - now, REST)
        dt = delay - self.strike_delay
        drag = b.k * np.linalg.norm(v)
        glide = dt * (FULL - HALF * drag * dt)
        x = p[IX] + v[IX] * glide - .038
        y = p[IY] + v[IY] * glide
        z = p[IZ] + v[IZ] * glide - HALF * GRAVITY * dt ** SQUARE
        wait = np.minimum(horizon, .094)
        move = horizon - wait
        impact = (vel[:PLANAR] - balance)[:, None] * np.minimum(.052, .61 * horizon)
        coast_x = .39 * (FULL - np.exp(-move / .39))
        coast_y = .49 * (FULL - np.exp(-move / .49))
        drive = bounded(self.track_gain * (self.queued - balance), self.accel)
        cx = wait * (balance[IX] + HALF * wait * drive[IX]) + coast_x * (balance[IX] + wait * drive[IX])
        cy = wait * (balance[IY] + HALF * wait * drive[IY]) + coast_y * (balance[IY] + wait * drive[IY])
        rx = x - pos[IX] - cx - impact[IX]
        ry = self.side * (y - pos[IY] - cy - impact[IY])
        rx -= bounded(rx - dx + shift, .62 * (move - coast_x))
        ry -= bounded(ry - .67, 1.46 * (move - coast_y))
        rz = z - pos[IZ]
        center = dx - shift + .019 + .28 * np.clip(times - b.launch - 1.05, REST, QUARTER)
        cost = 7 * (rx - center) ** SQUARE + 7 * (delay - .135) ** SQUARE
        cost += 48. * np.maximum(REST, self.guard - delay) ** SQUARE
        cost += 53 * (np.maximum(REST, rx - .415) ** SQUARE + np.maximum(REST, -.085 - rx) ** SQUARE)
        cost += 22 * np.maximum(REST, .385 - ry) ** SQUARE
        span = ry ** SQUARE + (rx - .12) ** SQUARE + 1.45 * np.maximum(REST, .065 - rz) ** SQUARE
        cost += 8 * np.maximum(REST, np.sqrt(span) - .88) ** SQUARE
        cost += 24 * np.maximum(REST, abs(rz) - self.toe_reach) ** SQUARE
        if self.side > REST and now > b.bounce - .29:
            need = np.clip((ry - .705) * 8, REST, FULL)
            cost += 6.2 * (FULL + 2.7 * need) * np.maximum(REST, 0.353 - z) ** SQUARE
            cost += 0.38 * np.maximum(REST, rx - .174) ** SQUARE * need
        i = int(np.argmin(cost))
        chosen = times[i]
        if ZERO < i < len(times) - UNIT:
            left_c, right_c = cost[i - UNIT] - cost[i], cost[i + UNIT] - cost[i]
            chosen += HALF * (times[UNIT] - times[ZERO]) * (left_c - right_c) / (left_c + right_c + TIME_EPS)
        return float(chosen)

    def approach(self, now, pos, vel, balance):
        b = self.ball
        first = self.launch != b.launch
        self.launch = b.launch
        if first:
            self.clear_ball = False
        age = now - b.launch
        early = b.bounce + self.strike_delay
        p, v = b.predict(early)
        if age < self.prepare or first:
            self.side = UNIT if p[IY] > ZERO else -UNIT
        s = self.side
        dx, dy = self.fore if s < ZERO else self.back
        horizon = early - now
        travel = s * (p[IY] - pos[IY] - np.clip(horizon, REST, .26) * vel[IY])
        reach = np.clip((travel - .75) * TRIPLE, REST, FULL)
        shift = reach * self.reach_shift
        deep = np.clip((-b.position[IX] - 2.6) * TRIPLE, REST, FULL)
        eligible = np.clip(self.swing_horizon - (b.bounce - b.launch), self.prefer_x, self.max_lead)
        delay = eligible + (self.deep_time - eligible) * deep
        sx = b.position[IX] + b.velocity[IX] * delay
        target = p[:PLANAR] - [dx - shift, s * (dy + .024 * reach)]
        target[IX] = np.clip(sx - dx, self.deep_x, self.long_x)
        target[IY] += v[IY] * (delay - self.strike_delay) - self.push_y * s
        if first:
            self.corner = False
            self.push = False
            self.target = target
            self.chase = True
        else:
            self.target += self.follow_gain * (target - self.target)
        hit_t = self.intercept(now, pos, vel, balance, p, v, dx, shift)
        if not first and self.hit - now < self.early_limit:
            hit_t = self.hit + float(np.clip(hit_t - self.hit, -.009, .009))
        self.hit = hit_t
        b.walk = self.walk
        self.strike_point, self.normal, self.racket_velocity = b.aim(self.hit, pos[IY])
        self.normal[IZ] -= .009 * np.clip((self.hit - b.launch - 1.05) * 6, REST, FULL)

    def act(self, obs, step):
        """Plan from the current ball and body estimates, then track the stroke at 50 Hz."""
        w, b = self.walk, self.ball
        now, active = obs["time"], b.update(obs)
        tracked = b.velocity is not None
        if self.normal is not None:
            b.calibrate(self.hit, self.normal, self.racket_velocity)
        self.v += .56 * (w.v - self.v)
        pos, vel = obs["root_pos"] + DT * self.v, self.v.copy()
        balance = w.balance_velocity
        if active and (self.launch != b.launch or self.hit - now > .027):
            self.approach(now, pos, vel, balance)
        t = self.hit - now
        if t < -SWING_BUFFER:
            self.strike_point = None
        latency = self.back_dead
        acc = bounded(self.track_gain * (self.queued - balance), self.accel)
        estimated = balance + latency * acc
        ahead = pos[:PLANAR] + latency * (estimated + balance) * HALF
        direction = self.recovery_pos - ahead
        recover = (direction - self.lag_return * estimated) * self.gain_return
        recover[IX] = bounded((direction[IX] - self.delay_depth * estimated[IX]) * self.gain_depth, self.xreturn)
        self.cmd = limit(recover, self.return_floor)

        wide = tracked and b.velocity[IX] < -8.1 and b.velocity[IY] > 2.0 and b.position[IY] > 1.5 and b.position[IY] > pos[IY] + HALF
        if self.chase and self.side < REST and .085 < now - self.launch < .085 + DT:
            gap = pos[IY] - self.strike_point[IY] - .92 + self.corner_tilt * balance[IY] - self.corner_rate * (t - self.corner_tilt)
            self.push = -.25 < gap < .45 and norm(balance) < .41
        press = self.push and self.chase and t > .29
        if self.chase and self.corner_when < now - self.launch < self.corner_when + DT and self.side < REST:
            shortfall = pos[IY] - self.strike_point[IY] - .92 + self.corner_tilt * balance[IY] - self.corner_rate * (t - self.corner_tilt)
            needed = self.strike_point[IX] - pos[IX] - .23 * balance[IX]
            self.corner = t > .74 and self.corner_low < shortfall < self.corner_high and self.corner_deep < needed < self.corner_front
            self.drive = self.chase_corner
            self.reach_plan = self.diagonal_reach if needed > HALF else self.running_reach
            if shortfall > .23 and needed < .55:
                self.drive = self.sprint_corner
                if abs(needed - .22) < .27 and balance[IY] < -self.dash_limit:
                    self.drive = self.burst_corner
        top, release, swing = self.drive
        if press:
            top = 3.09
        dash = press or (self.corner and self.chase and t > release)
        if self.chase and t > latency:
            remaining = t - latency
            s = self.side
            urgent = b.velocity[IX] < -7.86
            error = self.target - ahead
            delta = error - estimated * remaining
            stop = self.braking + .074 * abs(estimated)
            run = (error - stop * estimated) * self.travel
            run = np.clip(run, -self.max_burst, self.max_burst)
            run[IX] = bounded(run[IX], self.xspeed)
            if urgent and s * delta[IY] > .19:
                run[IX] = bounded(error[IX] * 5.0 - estimated[IX] * .7, self.boost_x)
                run[IY] = s * self.boost_y
            time_to_return = self.arrival + self.weight * np.clip(np.sign(self.target - self.recovery_pos) * (-delta) / .52, REST, FULL)
            self.cmd = np.where(remaining > time_to_return, run, self.cmd)
            if urgent and remaining > self.force_back:
                run[IX] = bounded((error[IX] - .147 * estimated[IX]) * 6.2, self.run_x)
                run[IY] = bounded((error[IY] - .13 * estimated[IY]) * 6.2, self.run_y)
                if s < REST and error[IX] < REST:
                    room = np.clip((-self.safe_zone * delta[IY] - self.reach_error) * DOUBLE, REST, FULL)
                    run[IX] = max(run[IX], -self.deep_slip - room * (self.run_x - self.deep_slip))
                if wide:
                    run[IX] = bounded(run[IX], 0.8)
                    run[IY] = 3.2
                    self.cmd = run
                else:
                    self.cmd = limit(run, self.aggressive)
            else:
                self.cmd = limit(self.cmd, self.max_speed)
            if dash:
                demand = -error[IY] + self.corner_trim * estimated[IY]
                self.cmd = np.array([bounded(run[IX], self.corner_speed), -bounded(demand * 7.0, top)])
                if press:
                    self.cmd[IX] = bounded((error[IX] - .21 * estimated[IX]) * 4.3, .55)
                if self.drive == self.burst_corner:
                    self.cmd[IX] = max(self.cmd[IX], 0.12)
        else:
            self.chase = False
        if not tracked and obs["ball_pos"][IX] > ZERO and obs["ball_vel_est"][IX] < 1.5:
            self.cmd = limit((direction - 0.25 * estimated) * 3.8, 1.50)
        self.queued += .28 * (self.cmd - self.queued)
        self.arm.lunge = None
        if self.corner and self.drive == self.chase_corner and REST < t < .31:
            self.arm.lunge = self.reach_plan * np.clip((.31 - t) * 9.0, REST, FULL)
        point = self.strike_point if now - self.launch > self.prepare else None
        if point is not None and now < b.bounce and t < 0.36:
            depth = point[IX] - pos[IX] - min(.25, t) * balance[IX]
            if depth < -0.235 and self.hit - b.bounce < 0.065:
                self.clear_ball = True
        if self.clear_ball:
            point = None
        if point is not None:
            dif = point - pos - np.clip(t, REST, .19) * vel
            far = max(abs(dif[IY]) - 1.065, abs(dif[IX] - .158) - .472)
            far -= np.clip((-b.velocity[IX] - 7.75) * DOUBLE, REST, FULL) * .078
            deficit = far - self.anticipation * max(REST, t - .16)
            blend = np.clip(FULL - deficit / .14, REST, FULL)
            if self.corner:
                blend = np.clip(FULL - (deficit - swing) / .14, REST, FULL)
            if wide:
                blend = FULL
            n = self.normal.copy()
            if self.arm.lunge is not None:
                blend = min(FULL, blend + self.arm.lunge[-DOUBLE])
                n[IZ] += self.arm.lunge[LAST]
            if self.side > ZERO and dif[IX] < .1:
                n[IZ] += 0.22 * np.clip((-dif[IZ] - 0.365) * 10, REST, FULL) * np.clip((.36 - t) * 9, REST, FULL)
            if self.side > REST and dif[IY] < .72 and dif[IZ] < -.125:
                force = np.clip((-n[IY] - n[IZ] - .16) * 11, REST, FULL) * np.clip((.30 - t) * 8, REST, FULL)
                n[IZ] -= 0.05 * force
            if self.side > REST and dif[IZ] < -.14:
                short = np.clip((-dif[IZ] - .14) * 6, REST, FULL)
                y = dif[IY] - min(t, .08) * (balance[IY] - vel[IY])
                stretch = np.clip((y - .72) * 8, REST, FULL)
                danger = np.clip((-dif[IZ] - .33) * 17, REST, FULL)
                urgency = max(stretch, danger) * short * np.clip((.31 - t) * 11, REST, FULL)
                n[IZ] += 0.026 * urgency
            else:
                urgency = REST
            n[IZ] += FACE_BIAS + .008 * (self.side < ZERO)
            racket_velocity = self.racket_velocity * (1.025 + 0.11 * urgency) * blend
        else:
            n = racket_velocity = None
            blend = REST
        if point is not None and now < b.bounce and dif[IX] < -.24 and (blend < .62 or pos[IZ] < .55):
            point = None
        self.arm.reach_down, self.arm.ease = self.reach_down, blend
        if point is not None and point[IZ] < .34:
            self.arm.reach_down = .452
        # Arm uses the outward face of the racket to index its two IK postures.
        self.arm.side_request = -self.side
        self.arm.running_backhand = np.clip((balance[IY] - .225) * 1.85, REST, FULL) if self.side > ZERO else REST
        self.arm.carry = self.final_swing - self.damping_swing * np.clip((abs(balance[IY]) - .67) * DOUBLE, REST, FULL)
        w.burst = np.clip((t - .235) * FOUR, REST, FULL) * np.clip((-b.velocity[IX] - 7.60) * 1.85, REST, FULL) if tracked else REST
        if tracked and t < -.09:
            load = np.clip((-direction[IX] - .24) * 2.6, REST, FULL)
            free = np.clip((1.31 - abs(balance[IY])) * 1.65, REST, FULL)
            w.burst = max(w.burst, .78 * load * free)
        if tracked and t > .37 and self.strike_point is not None:
            width = abs(self.strike_point[IY] - pos[IY] - .31 * balance[IY])
            w.burst = max(w.burst, np.clip((width - 1.13) * 2, 0, 1.0))
        w.front = Walker.front + .02 * press
        w.bow = REST
        w.edge_reach = REST
        extension = REST
        if point is not None and -.04 < t < .46:
            glide = np.clip(t, REST, .33)
            lateral = self.side * (point[IY] - pos[IY] - glide * (.72 * balance[IY] + .28 * vel[IY]))
            low = np.clip((.695 - point[IZ]) * 2.8, REST, FULL)
            gap = lateral + .056 * low - 0.886
            extension = np.clip(gap / 0.13, REST, FULL) * np.clip((.46 - t) * 5.7, REST, FULL)
            extension *= np.clip((t + .04) * 17, REST, FULL) * np.clip((.61 - t) * 8, REST, FULL)
            # Keep a bent elbow when the rebound will be beyond the
            # tip even at full extension. Release the torso for recovery.
            radius = lateral + .64 * (point[IZ] - pos[IZ] - .13)**SQUARE
            slack = 1.14 + .96 * max(REST, t - .18)
            reserve = np.clip(FULL + (slack - radius) / 0.11, REST, FULL)
            extension *= reserve
            w.bow = .82 * low * extension
            if self.side > REST:
                # Flex the stance beneath a low, extended backhand.
                radius = lateral + .66 * max(REST, pos[IZ] + .15 - point[IZ])**SQUARE
                lower = np.clip((radius - .86) * 9., REST, FULL) * np.clip((.52 - point[IZ]) * 7., REST, FULL)
                lower *= np.clip((.41 - t) * 8., REST, FULL) * np.clip((t + .04) * 20, REST, FULL)
                w.bow = max(w.bow, .76 * lower)
            if self.side < REST:
                low = np.clip((.39 - point[IZ]) * 10., REST, FULL)
                width = np.clip((lateral - .76) * 10., REST, FULL)
                lower = low * width * np.clip((.43 - t) * 7., REST, FULL)
                w.bow = max(w.bow, 1.25 * lower)
                # For a wide running forehand, move the hip under the
                # shoulder before the tip reaches the edge of its arc.
                rim = np.clip((lateral - 1.043) * 14., REST, FULL)
                rim *= np.clip((0.21 - t) * 11., REST, FULL)
                rim *= np.clip((-balance[IY] - .62) * TRIPLE, REST, FULL)
                w.edge_reach = rim * reserve * extension
                self.arm.ease += w.edge_reach * (FULL - self.arm.ease)
                racket_velocity *= FULL + 0.22 * w.edge_reach
            w.bow *= reserve
            blend = max(blend, extension)
            racket_velocity *= FULL + (1.08 - FULL) * extension
        self.arm.extension = extension
        w.extension = extension * self.side
        if point is not None:
            coast = np.clip((t - .035) * 12, REST, FULL)
            vel[IZ] *= FULL - .70 * coast
            vel[:PLANAR] += .39 * coast * (balance - vel[:PLANAR])
        w.upper = self.arm.reference(pos, vel, t, point, n, racket_velocity)
        w.drag = b.k
        w.spin = b.spin
        w.incoming = b.predict(self.hit)[UNIT] if point is not None else ORIGIN
        w.hit = t
        # Anticipate wrist tracking lag from the predicted flight to impact.
        w.flight_duration = max(REST, self.hit - self.launch) if tracked else REST
        w.normal, w.racket_velocity, w.point = self.normal, self.racket_velocity, point if blend > HALF else None
        # Plan through the first recovery steps while the ball is approaching.
        w.interception = None
        if tracked and self.strike_point is not None:
            reach_pos = self.strike_point[IY]
            w.interception = reach_pos, self.recovery_pos[IY], self.side, max(0.35, t + 0.72)
        return w.step(obs, self.cmd.copy())
