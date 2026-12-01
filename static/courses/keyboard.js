/* On-screen QWERTY keyboard and finger guide for the lesson player. Shows which key and finger come next. */
(function () {
    // Each key: [base, shifted, size class, label]
    const ROWS = [
        [['`', '~'], ['1', '!'], ['2', '@'], ['3', '#'], ['4', '$'], ['5', '%'], ['6', '^'], ['7', '&'], ['8', '*'], ['9', '('],
            ['0', ')'], ['-', '_'], ['=', '+'], ['Backspace', null, 'w20', 'backspace']],
        [['Tab', null, 'w15', 'tab'], ['q'], ['w'], ['e'], ['r'], ['t'], ['y'], ['u'], ['i'], ['o'], ['p'], ['[', '{'], [']', '}'],
            ['\\', '|', 'w15']],
        [['Caps', null, 'w18', 'caps lock'], ['a'], ['s'], ['d'], ['f', null, '', 'f', 'home'], ['g'], ['h'], ['j', null, '', 'j', 'home'],
            ['k'], ['l'], [';', ':'], ["'", '"'], ['Enter', null, 'w22', 'enter']],
        [['ShiftL', null, 'w25', 'shift'], ['z'], ['x'], ['c'], ['v'], ['b'], ['n'], ['m'], [',', '<'], ['.', '>'], ['/', '?'],
            ['ShiftR', null, 'w28', 'shift']],
        [['Space', null, 'space', 'space']],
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
    const NAMES = {
        en: { lp: 'left little finger', lr: 'left ring finger', lm: 'left middle finger', li: 'left index finger',
            ri: 'right index finger', rm: 'right middle finger', rr: 'right ring finger', rp: 'right little finger', th: 'thumb',
            shift: 'Shift', next: 'Next key', space: 'Space', enter: 'Enter' },
        bn: { lp: 'বাঁ হাতের কড়ে আঙুল', lr: 'বাঁ হাতের অনামিকা', lm: 'বাঁ হাতের মধ্যমা', li: 'বাঁ হাতের তর্জনী',
            ri: 'ডান হাতের তর্জনী', rm: 'ডান হাতের মধ্যমা', rr: 'ডান হাতের অনামিকা', rp: 'ডান হাতের কড়ে আঙুল', th: 'বুড়ো আঙুল',
            shift: 'Shift', next: 'পরের কী', space: 'Space', enter: 'Enter' },
    };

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

    function create(keyboardEl, handsEl, language) {
        const names = NAMES[language] || NAMES.en;
        const keys = {};
        if (keyboardEl) {
            ROWS.forEach((row) => {
                const rowEl = document.createElement('div');
                rowEl.className = 'kb-row';
                row.forEach(([base, shifted, size, label, mark]) => {
                    const key = document.createElement('span');
                    key.className = `kb-key f-${fingerOf[base]}${size ? ' kb-' + size : ''}${mark ? ' kb-home' : ''}`;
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
        const fingers = {};
        if (handsEl) {
            [['left', ['lp', 'lr', 'lm', 'li', 'th']], ['right', ['th', 'ri', 'rm', 'rr', 'rp']]].forEach(([side, list]) => {
                const hand = document.createElement('div');
                hand.className = 'hand hand-' + side;
                list.forEach((finger) => {
                    const el = document.createElement('span');
                    el.className = `finger finger-${finger} f-${finger}`;
                    hand.appendChild(el);
                    (fingers[finger] = fingers[finger] || []).push(el);
                });
                const palm = document.createElement('span');
                palm.className = 'palm';
                hand.appendChild(palm);
                handsEl.appendChild(hand);
            });
        }

        let lit = [];
        function clear() {
            lit.forEach((el) => el.classList.remove('is-next'));
            lit = [];
        }
        function light(el) {
            if (!el) return;
            el.classList.add('is-next');
            lit.push(el);
        }

        /** Highlights the key and finger for `char`. Returns a short text hint, or '' if the key is not on this keyboard. */
        function show(char) {
            clear();
            const entry = char === undefined ? null : charMap[char];
            if (!entry) return '';
            const finger = fingerOf[entry.key];
            light(keys[entry.key]);
            (fingers[finger] || []).forEach(light);
            let shiftText = '';
            if (entry.shift) {
                const shiftKey = finger && finger[0] === 'l' ? 'ShiftR' : 'ShiftL';
                light(keys[shiftKey]);
                (fingers[fingerOf[shiftKey]] || []).forEach(light);
                shiftText = ` + ${names.shift} (${names[fingerOf[shiftKey]]})`;
            }
            const label = entry.key === 'Space' ? names.space : entry.key === 'Enter' ? names.enter : char;
            return `${names.next}: ${label} · ${names[finger]}${shiftText}`;
        }

        return { show, clear };
    }

    window.LessonKeyboard = { create };
})();
