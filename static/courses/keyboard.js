/*
 * On-screen QWERTY keyboard with outline hands drawn over it. Fingertips rest on the home keys;
 * the finger for the next key reaches to it and is highlighted.
 */
(function () {
    // Each key: [name, shifted, size class, label, home mark]
    const ROWS = [
        [['`', '~'], ['1', '!'], ['2', '@'], ['3', '#'], ['4', '$'], ['5', '%'], ['6', '^'], ['7', '&'], ['8', '*'], ['9', '('],
            ['0', ')'], ['-', '_'], ['=', '+'], ['Backspace', null, 'w20', 'backspace']],
        [['Tab', null, 'w15', 'tab'], ['q'], ['w'], ['e'], ['r'], ['t'], ['y'], ['u'], ['i'], ['o'], ['p'], ['[', '{'], [']', '}'],
            ['\\', '|', 'w15']],
        [['Caps', null, 'w18', 'caps lock'], ['a'], ['s'], ['d'], ['f', null, '', 'f', 'home'], ['g'], ['h'], ['j', null, '', 'j', 'home'],
            ['k'], ['l'], [';', ':'], ["'", '"'], ['Enter', null, 'w22', 'enter']],
        [['ShiftL', null, 'w25', 'shift'], ['z'], ['x'], ['c'], ['v'], ['b'], ['n'], ['m'], [',', '<'], ['.', '>'], ['/', '?'],
            ['ShiftR', null, 'w28', 'shift']],
        [['CtrlL', null, 'w15', 'ctrl'], ['AltL', null, 'w12', 'alt'], ['Space', null, 'space', 'space'],
            ['AltR', null, 'w12', 'alt'], ['CtrlR', null, 'w15', 'ctrl']],
    ];
    const FINGERS = {
        lp: ['`', '1', 'q', 'a', 'z', 'Tab', 'Caps', 'ShiftL'],
        lr: ['2', 'w', 's', 'x'],
        lm: ['3', 'e', 'd', 'c'],
        li: ['4', '5', 'r', 't', 'f', 'g', 'v', 'b'],
        ri: ['6', '7', 'y', 'u', 'h', 'j', 'n', 'm'],
        rm: ['8', 'i', 'k', ','],
        rr: ['9', 'o', 'l', '.'],
        rp: ['0', '-', '=', 'p', '[', ']', '\\', ';', "'", '/', 'Enter', 'Backspace', 'ShiftR'],
        th: ['Space'],
    };
    const HOME = { lp: 'a', lr: 's', lm: 'd', li: 'f', ri: 'j', rm: 'k', rr: 'l', rp: ';' };
    const NAMES = {
        en: { lp: 'left little finger', lr: 'left ring finger', lm: 'left middle finger', li: 'left index finger',
            ri: 'right index finger', rm: 'right middle finger', rr: 'right ring finger', rp: 'right little finger', th: 'thumb',
            shift: 'Shift', next: 'Next key', space: 'Space', enter: 'Enter' },
        bn: { lp: 'বাঁ হাতের কড়ে আঙুল', lr: 'বাঁ হাতের অনামিকা', lm: 'বাঁ হাতের মধ্যমা', li: 'বাঁ হাতের তর্জনী',
            ri: 'ডান হাতের তর্জনী', rm: 'ডান হাতের মধ্যমা', rr: 'ডান হাতের অনামিকা', rp: 'ডান হাতের কড়ে আঙুল', th: 'বুড়ো আঙুল',
            shift: 'Shift', next: 'পরের কী', space: 'Space', enter: 'Enter' },
    };
    const SVG = 'http://www.w3.org/2000/svg';

    const fingerOf = {};
    Object.entries(FINGERS).forEach(([finger, keys]) => keys.forEach((key) => { fingerOf[key] = finger; }));

    // Character → key and whether Shift is needed
    const charMap = { ' ': { key: 'Space', shift: false }, '\n': { key: 'Enter', shift: false } };
    ROWS.flat().forEach(([base, shifted]) => {
        if (base.length !== 1) return;
        charMap[base] = { key: base, shift: false };
        if (shifted) charMap[shifted] = { key: base, shift: true };
        if (/[a-z]/.test(base)) charMap[base.toUpperCase()] = { key: base, shift: true };
    });

    const n = (v) => v.toFixed(1);

    /**
     * A finger: a tube along a curve from the tip A to the base B (below the keyboard), bending
     * through C. Narrower at the tip, with a rounded fingertip.
     */
    function finger(A, C, B, tipWidth, baseWidth) {
        const steps = 16;
        const left = [];
        const right = [];
        for (let i = 0; i <= steps; i++) {
            const t = i / steps;
            const u = 1 - t;
            const x = u * u * A.x + 2 * u * t * C.x + t * t * B.x;
            const y = u * u * A.y + 2 * u * t * C.y + t * t * B.y;
            const dx = 2 * u * (C.x - A.x) + 2 * t * (B.x - C.x);
            const dy = 2 * u * (C.y - A.y) + 2 * t * (B.y - C.y);
            const len = Math.hypot(dx, dy) || 1;
            const w = (tipWidth + (baseWidth - tipWidth) * Math.min(1, t * 1.8)) / 2;
            left.push([x - (dy / len) * w, y + (dx / len) * w]);
            right.push([x + (dy / len) * w, y - (dx / len) * w]);
        }
        const len0 = Math.hypot(C.x - A.x, C.y - A.y) || 1;
        const d = { x: (C.x - A.x) / len0, y: (C.y - A.y) / len0 };
        const k = tipWidth / 2 * 1.33;
        const pt = (q) => `${n(q[0])},${n(q[1])}`;
        let path = 'M' + pt(right[steps]);
        for (let i = steps - 1; i >= 0; i--) path += ' L' + pt(right[i]);
        path += ` C${n(right[0][0] - d.x * k)},${n(right[0][1] - d.y * k)} ${n(left[0][0] - d.x * k)},${n(left[0][1] - d.y * k)} ${pt(left[0])}`;
        for (let i = 1; i <= steps; i++) path += ' L' + pt(left[i]);
        return path + ' Z';
    }

    function create(keyboardEl, handsEl, language) {
        const names = NAMES[language] || NAMES.en;
        const keys = {};
        if (keyboardEl) {
            ROWS.forEach((row) => {
                const rowEl = document.createElement('div');
                rowEl.className = 'kb-row';
                row.forEach(([base, shifted, size, label, mark]) => {
                    const key = document.createElement('span');
                    key.className = `kb-key${size ? ' kb-' + size : ''}${mark ? ' kb-home' : ''}`;
                    if (shifted) {
                        key.innerHTML = '<small></small><b></b>';
                        key.firstChild.textContent = shifted;
                        key.lastChild.textContent = base;
                    } else {
                        key.textContent = label !== undefined ? label : base;
                    }
                    if (base.length > 1) key.classList.add('kb-word');
                    keys[base] = key;
                    rowEl.appendChild(key);
                });
                keyboardEl.appendChild(rowEl);
            });
        }

        let svg = null;
        if (handsEl && keyboardEl) {
            svg = document.createElementNS(SVG, 'svg');
            svg.setAttribute('class', 'kb-hands-svg');
            svg.setAttribute('focusable', 'false');
            handsEl.appendChild(svg);
        }

        let lit = [];
        let reach = {}; // finger → key it is reaching for

        const LEAN = { lp: 1.35, lr: 1.15, lm: 1.0, li: 0.85, ri: 0.85, rm: 1.0, rr: 1.15, rp: 1.35 };
        const SCALE = { lp: 0.78, lr: 0.88, lm: 0.92, li: 0.9, ri: 0.9, rm: 0.92, rr: 0.88, rp: 0.78, tl: 1, tr: 1 };
        const ORDER = ['lp', 'lr', 'lm', 'li', 'tl', 'rp', 'rr', 'rm', 'ri', 'tr'];
        const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        let current = null;
        let frameId = null;

        /** Where every finger rests or reaches, in the hands layer's coordinates. */
        function layout() {
            const box = handsEl.getBoundingClientRect();
            const rect = (name) => keys[name].getBoundingClientRect();
            const center = (name) => {
                const r = rect(name);
                return { x: r.left - box.left + r.width / 2, y: r.top - box.top + r.height / 2 };
            };
            const kw = rect('f').width;
            const bottom = box.height + kw * 0.8;
            const space = rect('Space');
            const fingers = {};
            Object.keys(HOME).forEach((f) => {
                const side = f[0] === 'l' ? -1 : 1;
                const home = center(HOME[f]);
                fingers[f] = {
                    side, kw,
                    tip: reach[f] ? center(reach[f]) : home,
                    base: { x: home.x + side * LEAN[f] * kw, y: bottom },
                    tipWidth: kw * 0.66 * SCALE[f], baseWidth: kw * 0.98 * SCALE[f],
                    active: !!reach[f],
                };
            });
            const spaceY = space.top - box.top + space.height * 0.5;
            [['tl', -1, 0.12], ['tr', 1, 0.55]].forEach(([f, side, at]) => {
                const tip = { x: space.left - box.left + space.width * at, y: spaceY };
                fingers[f] = {
                    side, kw, tip,
                    base: { x: tip.x - side * kw * 1.6, y: bottom + kw * 0.6 },
                    tipWidth: kw * 0.74, baseWidth: kw * 1.05,
                    active: !!reach.th && f === 'tr',
                };
            });
            return { fingers, width: box.width, height: box.height };
        }

        function render(L, tips) {
            svg.setAttribute('viewBox', `0 0 ${n(L.width)} ${n(L.height)}`);
            const order = ORDER.filter((f) => !L.fingers[f].active).concat(ORDER.filter((f) => L.fingers[f].active));
            svg.replaceChildren(...order.map((f) => {
                const g = L.fingers[f];
                const A = tips[f];
                const B = g.base;
                const len = Math.hypot(B.x - A.x, B.y - A.y) || 1;
                // Bend the finger slightly away from the middle of the hand
                const bend = g.kw * 0.35 * (g.side === -1 ? 1 : -1);
                const C = { x: (A.x + B.x) / 2 + (-(B.y - A.y) / len) * bend, y: (A.y + B.y) / 2 + ((B.x - A.x) / len) * bend };
                const path = document.createElementNS(SVG, 'path');
                path.setAttribute('d', finger(A, C, B, g.tipWidth, g.baseWidth));
                path.setAttribute('class', g.active ? 'kb-finger kb-finger-active' : 'kb-finger');
                return path;
            }));
        }

        function draw(animate) {
            if (!svg || !keyboardEl.offsetWidth || handsEl.hidden) return;
            const L = layout();
            const target = {};
            Object.keys(L.fingers).forEach((f) => { target[f] = L.fingers[f].tip; });
            if (frameId) cancelAnimationFrame(frameId);
            if (!animate || !current || reduceMotion) {
                current = target;
                render(L, current);
                return;
            }
            const from = current;
            const started = performance.now();
            const step = (now) => {
                const t = Math.min(1, (now - started) / 160);
                const e = 1 - Math.pow(1 - t, 3);
                current = {};
                Object.keys(target).forEach((f) => {
                    const a = from[f] || target[f];
                    current[f] = { x: a.x + (target[f].x - a.x) * e, y: a.y + (target[f].y - a.y) * e };
                });
                render(L, current);
                frameId = t < 1 ? requestAnimationFrame(step) : null;
            };
            frameId = requestAnimationFrame(step);
        }

        if (keyboardEl && window.ResizeObserver) new ResizeObserver(() => draw(false)).observe(keyboardEl);

        function clear() {
            lit.forEach((el) => el.classList.remove('is-next'));
            lit = [];
            reach = {};
        }
        function light(name) {
            const el = keys[name];
            if (!el) return;
            el.classList.add('is-next');
            lit.push(el);
            if (fingerOf[name]) reach[fingerOf[name]] = name;
        }

        /** Highlights the key and finger for `char`. Returns a short text hint, or '' if the key is not on this keyboard. */
        function show(char) {
            clear();
            const entry = char === undefined ? null : charMap[char];
            if (!entry) {
                draw(true);
                return '';
            }
            const fingerName = fingerOf[entry.key];
            light(entry.key);
            let shiftText = '';
            if (entry.shift) {
                const shiftKey = fingerName && fingerName[0] === 'l' ? 'ShiftR' : 'ShiftL';
                light(shiftKey);
                shiftText = ` + ${names.shift} (${names[fingerOf[shiftKey]]})`;
            }
            draw(true);
            const label = entry.key === 'Space' ? names.space : entry.key === 'Enter' ? names.enter : char;
            return `${names.next}: ${label} · ${names[fingerName]}${shiftText}`;
        }

        return { show, clear: () => { clear(); draw(true); }, redraw: () => draw(false) };
    }

    window.LessonKeyboard = { create };
})();
