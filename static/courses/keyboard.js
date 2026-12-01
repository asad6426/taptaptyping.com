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
    const WIDTH = { lp: 0.66, lr: 0.74, lm: 0.78, li: 0.8, ri: 0.8, rm: 0.78, rr: 0.74, rp: 0.66 };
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

    /** A finger: a capsule from the tip A to the base B, open at the base so it joins the palm. */
    function finger(A, B, r) {
        const len = Math.hypot(B.x - A.x, B.y - A.y) || 1;
        const d = { x: (B.x - A.x) / len, y: (B.y - A.y) / len };
        const p = { x: -d.y, y: d.x };
        const k = r * 1.33;
        const a1 = { x: A.x + p.x * r, y: A.y + p.y * r };
        const a2 = { x: A.x - p.x * r, y: A.y - p.y * r };
        const outline = `M${n(B.x + p.x * r)},${n(B.y + p.y * r)} L${n(a1.x)},${n(a1.y)} `
            + `C${n(a1.x - d.x * k)},${n(a1.y - d.y * k)} ${n(a2.x - d.x * k)},${n(a2.y - d.y * k)} ${n(a2.x)},${n(a2.y)} `
            + `L${n(B.x - p.x * r)},${n(B.y - p.y * r)}`;
        // Fingernail near the tip
        const c = { x: A.x + d.x * r * 0.75, y: A.y + d.y * r * 0.75 };
        const s = r * 0.5;
        const nail = `M${n(c.x + p.x * s)},${n(c.y + p.y * s)} C${n(c.x + p.x * s - d.x * s * 1.6)},${n(c.y + p.y * s - d.y * s * 1.6)} `
            + `${n(c.x - p.x * s - d.x * s * 1.6)},${n(c.y - p.y * s - d.y * s * 1.6)} ${n(c.x - p.x * s)},${n(c.y - p.y * s)}`;
        return outline + ' ' + nail;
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

        function draw() {
            if (!svg || !keyboardEl.offsetWidth || handsEl.hidden) return;
            const box = handsEl.getBoundingClientRect();
            const kb = keyboardEl.getBoundingClientRect();
            const W = box.width;
            const H = box.height;
            const rect = (name) => keys[name].getBoundingClientRect();
            const center = (name) => {
                const r = rect(name);
                return { x: r.left - box.left + r.width / 2, y: r.top - box.top + r.height / 2 };
            };
            const kw = rect('f').width;
            const kh = rect('f').height;
            const baseY = kb.bottom - box.top + kh * 0.45;
            const space = rect('Space');
            const shapes = [];

            ['l', 'r'].forEach((side) => {
                const order = side === 'l' ? ['lp', 'lr', 'lm', 'li'] : ['ri', 'rm', 'rr', 'rp'];
                const homes = order.map((f) => center(HOME[f]));
                const middle = (homes[0].x + homes[3].x) / 2;
                const bases = {};
                order.forEach((f, i) => {
                    const home = homes[i];
                    const drop = f[1] === 'p' ? kh * 0.45 : f[1] === 'i' ? kh * 0.15 : f[1] === 'r' ? kh * 0.05 : 0;
                    bases[f] = { x: home.x + (middle - home.x) * 0.12, y: baseY + drop };
                    const tip = reach[f] ? center(reach[f]) : { x: home.x, y: home.y + kh * 0.1 };
                    shapes.push({ d: finger(tip, bases[f], kw * WIDTH[f] / 2), active: !!reach[f] });
                });
                const pinky = side === 'l' ? 'lp' : 'rp';
                const index = side === 'l' ? 'li' : 'ri';
                const out = side === 'l' ? -1 : 1;
                const outerX = bases[pinky].x + out * kw * WIDTH[pinky] / 2;
                const innerX = bases[index].x - out * kw * WIDTH[index] / 2;
                // Thumb rests on the space bar
                const thumbBase = { x: innerX - out * kw * 0.15, y: baseY + kh * 0.95 };
                const thumbTip = { x: space.left - box.left + space.width * (side === 'l' ? 0.3 : 0.7), y: space.top - box.top + space.height * 0.55 };
                const thumbActive = !!reach.th && side === 'r';
                shapes.unshift({ d: finger(thumbTip, thumbBase, kw * 0.42), active: thumbActive });
                // Palm: filled shape plus the two side edges
                const bottom = H + 30;
                const outerBottom = outerX - out * kw * 0.35;
                const innerBottom = thumbBase.x + out * kw * 0.9;
                const thumbLow = { x: thumbBase.x - out * kw * 0.3, y: thumbBase.y + kh * 0.4 };
                shapes.unshift({ palm: true,
                    fill: `M${n(outerX)},${n(bases[pinky].y)} C${n(outerX)},${n(bases[pinky].y + kh)} ${n(outerBottom)},${n(bottom - kh)} ${n(outerBottom)},${n(bottom)} `
                        + `L${n(innerBottom)},${n(bottom)} C${n(innerBottom)},${n(bottom - kh * 0.8)} ${n(thumbLow.x)},${n(thumbLow.y + kh * 0.6)} ${n(thumbLow.x)},${n(thumbLow.y)} `
                        + `L${n(innerX)},${n(bases[index].y)} Z`,
                    d: `M${n(outerX)},${n(bases[pinky].y)} C${n(outerX)},${n(bases[pinky].y + kh)} ${n(outerBottom)},${n(bottom - kh)} ${n(outerBottom)},${n(bottom)} `
                        + `M${n(innerBottom)},${n(bottom)} C${n(innerBottom)},${n(bottom - kh * 0.8)} ${n(thumbLow.x)},${n(thumbLow.y + kh * 0.6)} ${n(thumbLow.x)},${n(thumbLow.y)}` });
            });

            svg.setAttribute('viewBox', `0 0 ${n(W)} ${n(H)}`);
            const ordered = shapes.filter((s) => s.palm).concat(shapes.filter((s) => !s.palm && !s.active), shapes.filter((s) => s.active));
            svg.replaceChildren(...ordered.flatMap((s) => {
                const out = [];
                if (s.fill) {
                    const fill = document.createElementNS(SVG, 'path');
                    fill.setAttribute('d', s.fill);
                    fill.setAttribute('class', 'kb-palm');
                    out.push(fill);
                }
                const path = document.createElementNS(SVG, 'path');
                path.setAttribute('d', s.d);
                path.setAttribute('class', s.palm ? 'kb-palm-edge' : s.active ? 'kb-finger kb-finger-active' : 'kb-finger');
                out.push(path);
                return out;
            }));
        }

        if (keyboardEl && window.ResizeObserver) new ResizeObserver(() => draw()).observe(keyboardEl);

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
                draw();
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
            draw();
            const label = entry.key === 'Space' ? names.space : entry.key === 'Enter' ? names.enter : char;
            return `${names.next}: ${label} · ${names[fingerName]}${shiftText}`;
        }

        return { show, clear: () => { clear(); draw(); }, redraw: draw };
    }

    window.LessonKeyboard = { create };
})();
