import numpy as np,math
def pda(t, s, UI, taps=(1.0,), mask_h=0, mask_w_ui=0, jitter_ui=0, xt=0.0, absolute=None, t0=50, shape='rect'):
    """worst-case eye from a step response s(t) (baseline 0). Returns dict.
    absolute=(vil, vih, vlow, vhigh): fixed thresholds instead of a trained Vref."""
    dt = t[1] - t[0]; n = int(round(UI / dt))
    sh = np.concatenate([np.zeros(n), s[:-n]]); p = s - sh
    if len(taps) > 1:
        pe = np.zeros_like(p)
        for k, c in enumerate(taps): pe += c * np.concatenate([np.zeros(k * n), p[:len(p) - k * n]])
        p = pe
    k0 = int(np.flatnonzero(s >= 0.5*s[-1])[0]) + n//2
    nph = n; ph = np.arange(k0 - n // 2, k0 - n // 2 + nph)
    K = np.arange(-3, int((len(p) - k0) / n) - 1)
    idx = ph[:, None] + K[None, :] * n
    valid = (idx >= 0) & (idx < len(p))
    vals = np.where(valid, p[np.clip(idx, 0, len(p) - 1)], 0.0)
    main = vals[:, list(K).index(0)]
    others = vals.copy(); others[:, list(K).index(0)] = 0
    ones = main + np.minimum(others, 0).sum(1) - xt
    zeros = np.maximum(others, 0).sum(1) + xt
    ones_best = main + np.maximum(others, 0).sum(1); zeros_best = np.minimum(others, 0).sum(1)
    final = s[-1]
    if absolute:   # single-ended thresholds, levels shifted to absolute volts
        vil, vih, vlo = absolute[0], absolute[1], absolute[2]
        o = ones + vlo; z = zeros + vlo
        okp = (o >= vih) & (z <= vil)
    W = int(math.ceil((mask_w_ui + jitter_ui) * n)); W = max(W, 1)
    best = (-1e9, None)
    for st in range(0, nph - W + 1):
        if absolute:
            m = min(np.min(o[st:st + W]) - vih, vil - np.max(z[st:st + W]))
        else:
            m = np.min(ones[st:st + W]) - np.max(zeros[st:st + W]) - mask_h
        if m > best[0]: best = (m, st)
    if shape == 'diamond' and not absolute:
        # HDMI / PCIe style mask: width at the crossing (Vref) >= w + jitter, height in the eye centre >= h
        op = ones - zeros
        w_cross = int((op > 0).sum()) / n
        c = max(1, int(0.05 * n))
        h_ctr = max(np.min(op[i:i + c]) for i in range(0, nph - c + 1))
        hm = h_ctr - mask_h; wm = w_cross - (mask_w_ui + jitter_ui)
        best = (min(hm, wm * mask_h / max(mask_w_ui, 1e-9)), None)
        return dict(height_mV=float(h_ctr * 1000), width_UI=float(w_cross), height_margin_mV=float(hm * 1000), width_margin_UI=float(wm),
                    mask_margin_mV=float(best[0] * 1000), pass_=bool(hm >= 0 and wm >= 0), swing_mV=float(final * 1000),
                    overshoot_mV=float((np.max(ones_best) - final) * 1000), undershoot_mV=float(np.min(zeros_best) * 1000), xtalk_mV=float(xt * 1000), mask='diamond')
    if absolute: width = int(okp.sum()) / n
    else:
        width = int(((ones - zeros) >= mask_h).sum()) / n
    res = dict(height_mV=float((np.max(ones - zeros)) * 1000), width_UI=float(width),
               mask_margin_mV=float(best[0] * 1000), pass_=bool(best[0] >= 0), swing_mV=float(final * 1000),
               overshoot_mV=float((np.max(ones_best) - final) * 1000), undershoot_mV=float(np.min(zeros_best) * 1000),
               xtalk_mV=float(xt * 1000))
    if absolute:
        res['high_min_V'] = float(np.max(o)); res['low_max_V'] = float(np.min(z))
    return res
