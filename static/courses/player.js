/* Runs a lesson or a Today's Plan: one exercise at a time on the shared typing engine. */
(function () {
    const config = JSON.parse(document.getElementById('playerConfig').textContent);
    const { TypingSession } = window.TypingEngine;
    const IDLE_LIMIT_MS = 5000;
    const BREAK_AFTER_MS = 20 * 60 * 1000;
    const GUEST_KEY = 'courseProgress';
    const bn = config.language === 'bn';
    const T = bn ? {
        exercise: 'অনুশীলন', of: 'এর মধ্যে', start: 'টাইপ শুরু করুন। প্রথম অক্ষর থেকে সময় গোনা শুরু হবে।',
        accuracy: 'নির্ভুলতা', speed: 'গতি', next: 'পরের অনুশীলন', skip: 'বাদ দিন', retry: 'আবার চেষ্টা করুন',
        saved: 'অগ্রগতি সংরক্ষিত হয়েছে।', guest: 'অগ্রগতি এই ব্রাউজারে রাখা হলো। স্থায়ীভাবে রাখতে লগইন করুন।',
        offline: 'সংযোগ নেই, তাই এই ফল সংরক্ষণ হয়নি।', done: 'পাঠ শেষ', nextLesson: 'পরের পাঠ', course: 'কোর্সে ফিরুন',
        review: 'ছোট পুনরালোচনা করুন', paste: 'এখানে পেস্ট করা যাবে না।', placement: 'আপনার জন্য প্রস্তাবিত শুরু', planDone: 'আজকের পরিকল্পনা শেষ',
        time: 'বাকি সময়', progress: 'অগ্রগতি', notSaved: 'ফলটি গ্রহণ করা যায়নি।',
    } : {
        exercise: 'Exercise', of: 'of', start: 'Start typing. The timer starts with your first character.',
        accuracy: 'Accuracy', speed: 'Speed', next: 'Next exercise', skip: 'Skip', retry: 'Try again',
        saved: 'Progress saved.', guest: 'Progress kept in this browser. Sign in to keep it everywhere.',
        offline: 'You seem to be offline, so this result was not saved.', done: 'Lesson finished', nextLesson: 'Next lesson',
        course: 'Back to the course', review: 'Do the short review', paste: 'Pasting is turned off here.',
        placement: 'Suggested starting point', planDone: "Today's plan is done", time: 'Time left', progress: 'Progress',
        notSaved: 'This result could not be accepted.',
    };
    const fill = (text, values) => text.replace(/\{(\w+)\}/g, (m, key) => (key in values ? values[key] : m));

    const $ = (id) => document.getElementById(id);
    const display = $('practiceText');
    const input = $('typingInput');
    const statusLine = $('typingStatus');
    const counter = $('exerciseCounter');
    const timer = $('timerValue');
    const timerLabel = $('timerLabel');
    const feedback = $('exerciseFeedback');
    const summary = $('lessonSummary');
    const nextButton = $('nextExercise');
    const skipButton = $('skipExercise');

    let index = 0;
    let session = null;
    let composing = false;
    let tick = null;
    let lastInput = null;
    let activeMs = 0;
    let practiceMs = 0;
    const results = [];

    const PREFS_KEY = 'lessonPlayerPrefs';
    const prefs = Object.assign({ keyboard: true, hands: true, sound: false, size: 1 }, (() => {
        try { return JSON.parse(localStorage.getItem(PREFS_KEY) || '{}'); } catch (error) { return {}; }
    })());
    function savePrefs() {
        try { localStorage.setItem(PREFS_KEY, JSON.stringify(prefs)); } catch (error) { /* kept for this visit */ }
    }
    const stage = $('typingStage');
    const keyboardEl = $('keyboard');
    const handsEl = $('hands');
    const fingerHint = $('fingerHint');
    const keyboard = window.LessonKeyboard && (keyboardEl || handsEl)
        ? window.LessonKeyboard.create(keyboardEl, handsEl, config.language) : null;
    const SIZES = ['crs-size-s', 'crs-size-m', 'crs-size-l'];
    let audio = null;
    let lastIncorrect = 0;

    function beep() {
        if (!prefs.sound) return;
        try {
            audio = audio || new (window.AudioContext || window.webkitAudioContext)();
            const osc = audio.createOscillator();
            const gain = audio.createGain();
            osc.frequency.value = 180;
            gain.gain.setValueAtTime(0.08, audio.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.12);
            osc.connect(gain).connect(audio.destination);
            osc.start();
            osc.stop(audio.currentTime + 0.12);
        } catch (error) { /* no sound support */ }
    }

    function applyPrefs() {
        if (keyboardEl) $('keyboardWrap').hidden = !prefs.keyboard;
        if (handsEl) handsEl.hidden = !prefs.hands;
        if (keyboard) keyboard.redraw();
        if (fingerHint) fingerHint.hidden = !prefs.keyboard && !prefs.hands;
        [['toggleKeyboard', prefs.keyboard], ['toggleHands', prefs.hands], ['toggleSound', prefs.sound]].forEach(([id, on]) => {
            if ($(id)) $(id).setAttribute('aria-pressed', String(on));
        });
        stage.classList.remove(...SIZES);
        stage.classList.add(SIZES[prefs.size] || SIZES[1]);
    }

    function showFocusHint() {
        const hint = $('startHint');
        if (hint) hint.hidden = !session || session.finished || document.activeElement === input;
    }

    function now() {
        return performance.now();
    }

    function csrfToken() {
        const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return match ? decodeURIComponent(match[1]) : '';
    }

    function post(url, body) {
        return fetch(url, {
            method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
            body: JSON.stringify(body),
        });
    }

    function loadGuest() {
        try {
            return JSON.parse(localStorage.getItem(GUEST_KEY) || '{}');
        } catch (error) {
            return {};
        }
    }

    function saveGuest(item, result) {
        const data = loadGuest();
        const lesson = data[item.lessonId] || { best: {} };
        lesson.best[item.exerciseId] = Math.max(lesson.best[item.exerciseId] || 0, result.accuracy / 100);
        data[item.lessonId] = lesson;
        try {
            localStorage.setItem(GUEST_KEY, JSON.stringify(data));
        } catch (error) {
            // Progress still shows for this visit
        }
    }

    function formatTime(seconds) {
        const whole = Math.ceil(seconds);
        return Math.floor(whole / 60) + ':' + String(whole % 60).padStart(2, '0');
    }

    function render() {
        const position = session.units.length;
        const start = Math.max(0, position - 120);
        const end = Math.min(session.target.length, start + 400);
        const fragment = document.createDocumentFragment();
        for (let i = start; i < end; i++) {
            const span = document.createElement('span');
            span.className = 'unit ' + session.state(i);
            if (i === position) span.classList.add('current');
            span.textContent = session.target[i] === '\n' ? '↵\n' : session.target[i];
            fragment.appendChild(span);
        }
        display.replaceChildren(fragment);
        const current = display.querySelector('.current');
        if (current) current.scrollIntoView({ block: 'nearest' });
        $('progressBar').style.width = Math.min(100, position / Math.max(session.target.length, 1) * 100) + '%';
        if (keyboard) {
            const hint = session.finished ? (keyboard.clear(), '') : keyboard.show(session.target[position]);
            if (fingerHint) fingerHint.textContent = hint;
        }
        showFocusHint();
    }

    function updateStats() {
        const item = config.items[index];
        if (item.seconds) {
            timerLabel.textContent = T.time;
            timer.textContent = formatTime(session.remaining(now()));
        } else {
            timerLabel.textContent = T.progress;
            timer.textContent = Math.min(100, Math.round(session.units.length / Math.max(session.target.length, 1) * 100)) + '%';
        }
        const live = session.results(now());
        $('liveAccuracy').textContent = live.attempts ? Math.round(live.accuracy) + '%' : '-';
        $('liveSpeed').textContent = live.elapsedSec >= 2 ? Math.round(config.locale === 'bn' ? live.cpm : live.wpm) : '-';
    }

    function startExercise() {
        clearInterval(tick);
        tick = null;
        const item = config.items[index];
        session = new TypingSession({
            target: item.text, locale: config.locale, durationSec: item.seconds || null, endOnComplete: !item.seconds,
        });
        composing = false;
        lastInput = null;
        activeMs = 0;
        lastIncorrect = 0;
        counter.textContent = `${T.exercise} ${index + 1} ${T.of} ${config.items.length} · ${item.label}`;
        feedback.hidden = true;
        summary.hidden = true;
        nextButton.hidden = true;
        skipButton.hidden = !item.optional;
        input.value = '';
        input.disabled = false;
        statusLine.textContent = T.start;
        render();
        updateStats();
        input.focus({ preventScroll: true });
    }

    function commit() {
        const time = now();
        if (lastInput !== null) activeMs += Math.min(time - lastInput, IDLE_LIMIT_MS);
        lastInput = time;
        if (input.value.endsWith('\n') && session.target[session.units.length] !== '\n') {
            input.value = input.value.slice(0, -1);
        }
        session.input(input.value, time);
        const incorrect = session.results(time).incorrectUnits;
        if (incorrect > lastIncorrect) beep();
        lastIncorrect = incorrect;
        if (session.startedAt !== null && tick === null && session.durationSec) {
            tick = setInterval(() => {
                if (session.expire(now())) finishExercise();
                else updateStats();
            }, 200);
        }
        if (session.startedAt !== null) statusLine.textContent = '';
        if (session.finished) {
            finishExercise();
            return;
        }
        render();
        updateStats();
    }

    async function finishExercise() {
        clearInterval(tick);
        tick = null;
        input.disabled = true;
        render();
        updateStats();
        const item = config.items[index];
        const r = session.results(now());
        practiceMs += activeMs;
        results.push({ item, result: r });
        const speed = config.locale === 'bn' ? `${r.cpm} CPM` : `${r.wpm} WPM`;
        $('resultLine').textContent = `${T.accuracy}: ${r.accuracy}% · ${T.speed}: ${speed}`;
        $('srSummary').textContent = fill(config.copy.results_screen_reader_summary, {
            accuracy: Math.round(r.accuracy), speed: Math.round(r.wpm), errors: r.incorrectUnits,
        });
        let note = '';
        let placement = null;
        if (config.signedIn) {
            try {
                const response = await post(config.resultUrl, {
                    course: config.course, exerciseId: item.exerciseId, accuracy: r.accuracy / 100, attempts: r.attempts,
                    correctUnits: r.correctUnits, incorrectUnits: r.incorrectUnits, corrections: r.corrections,
                    elapsedSec: Math.max(r.elapsedSec, 0.5), activeSec: Math.min(activeMs / 1000, Math.max(r.elapsedSec, 0.5)),
                    unitStats: session.unitStats(), fromPlan: !!config.fromPlan,
                    deviceClass: navigator.maxTouchPoints > 0 && matchMedia('(pointer: coarse)').matches ? 'touch' : 'desktop',
                });
                const data = await response.json();
                note = data.success ? T.saved : (data.error || T.notSaved);
                if (data.placement) placement = data.placement;
                item.serverStatus = data.status;
            } catch (error) {
                note = T.offline;
            }
        } else {
            saveGuest(item, r);
            note = T.guest;
        }
        $('saveNote').textContent = note;
        feedback.hidden = false;
        if (practiceMs > BREAK_AFTER_MS) {
            $('breakNote').textContent = fill(config.copy.break_reminder, { minutes: Math.round(practiceMs / 60000) });
        }
        if (placement) showPlacement(placement);
        if (nextRequired() === null) {
            showSummary(placement);
        } else {
            nextButton.hidden = false;
            nextButton.focus({ preventScroll: true });
        }
    }

    function nextRequired() {
        // The optional review is offered from the summary instead of being part of the run
        for (let i = index + 1; i < config.items.length; i++) {
            if (!config.items[i].optional || config.fromPlan) return i;
        }
        return null;
    }

    function showPlacement(p) {
        const box = $('placementBox');
        box.hidden = false;
        $('placementText').textContent = `${T.placement}: ${p.title} (${T.accuracy} ${p.accuracy}%)`;
        $('placementLink').href = p.url;
    }

    async function guestPlacement() {
        const scored = results.filter((x) => x.item.type === 'assessment');
        if (!scored.length) return null;
        const accuracy = scored.reduce((s, x) => s + x.result.accuracy, 0) / scored.length / 100;
        const speed = scored.reduce((s, x) => s + (config.locale === 'bn' ? x.result.cpm : x.result.wpm), 0) / scored.length;
        try {
            const response = await post(config.placementUrl, { course: config.course, accuracy, speed });
            return response.ok ? (await response.json()).placement : null;
        } catch (error) {
            return null;
        }
    }

    async function showSummary(placement) {
        summary.hidden = false;
        const lines = [];
        if (config.fromPlan) {
            $('summaryTitle').textContent = T.planDone;
        } else {
            $('summaryTitle').textContent = T.done;
            const rules = config.passRules;
            const evaluated = results.filter((x) => rules && rules.evaluated_on.includes(x.item.type));
            if (rules && rules.min_accuracy !== null && evaluated.length) {
                const best = Math.max(...evaluated.map((x) => x.result.accuracy));
                const target = Math.round(rules.min_accuracy * 100);
                const passed = best >= target;
                lines.push(passed ? fill(config.copy.result_passed, { accuracy: best }) :
                    fill(config.copy.result_not_yet, { accuracy: best, target }));
                const status = results[results.length - 1].item.serverStatus;
                if (status === 'mastered') lines.push(config.copy.result_mastered);
                $('nextLessonLink').hidden = !passed || !config.nextUrl;
                $('retryButton').hidden = passed;
                const review = config.items.find((i) => i.type === 'review');
                $('reviewButton').hidden = passed || !review;
            } else {
                $('nextLessonLink').hidden = !config.nextUrl;
            }
            if (config.kind === 'placement' && !placement && !config.signedIn) {
                placement = await guestPlacement();
                if (placement) showPlacement(placement);
            }
        }
        const best = results.reduce((a, b) => (b.result.accuracy > a.result.accuracy ? b : a), results[0]);
        if (best) lines.unshift(fill(config.copy.result_achievement, { achievement: `${best.item.label}, ${best.result.accuracy}%` }));
        $('summaryLines').replaceChildren(...lines.map((text) => {
            const p = document.createElement('p');
            p.textContent = text;
            return p;
        }));
        $('summaryTitle').focus();
    }

    input.addEventListener('compositionstart', () => { composing = true; });
    input.addEventListener('compositionupdate', (event) => { if (session) session.compose(event.data); });
    input.addEventListener('compositionend', () => {
        composing = false;
        commit();
    });
    input.addEventListener('input', (event) => {
        if (composing || event.isComposing) return;
        commit();
    });
    input.addEventListener('keydown', (event) => {
        if (event.key !== 'Enter' || composing || event.isComposing) return;
        if (session.target[session.units.length] !== '\n') event.preventDefault();
    });
    input.addEventListener('paste', (event) => {
        event.preventDefault();
        statusLine.textContent = T.paste;
    });
    stage.addEventListener('click', (event) => {
        if (!event.target.closest('button, a') && !input.disabled) input.focus({ preventScroll: true });
    });
    input.addEventListener('focus', showFocusHint);
    input.addEventListener('blur', showFocusHint);
    $('restartButton').addEventListener('click', () => {
        if (index < config.items.length) startExercise();
    });
    [['toggleKeyboard', 'keyboard'], ['toggleHands', 'hands'], ['toggleSound', 'sound']].forEach(([id, key]) => {
        if (!$(id)) return;
        $(id).addEventListener('click', () => {
            prefs[key] = !prefs[key];
            savePrefs();
            applyPrefs();
        });
    });
    $('toggleSize').addEventListener('click', () => {
        prefs.size = (prefs.size + 1) % SIZES.length;
        savePrefs();
        applyPrefs();
    });
    applyPrefs();
    document.addEventListener('visibilitychange', () => {
        if (!document.hidden && session && !session.finished && session.expire(now())) finishExercise();
        lastInput = null;
    });
    nextButton.addEventListener('click', () => {
        index += 1;
        startExercise();
    });
    skipButton.addEventListener('click', () => {
        if (index + 1 < config.items.length) {
            index += 1;
            startExercise();
        } else {
            input.disabled = true;
            showSummary(null);
        }
    });
    $('retryButton').addEventListener('click', () => window.location.reload());
    $('reviewButton').addEventListener('click', () => {
        summary.hidden = true;
        index = config.items.findIndex((i) => i.type === 'review');
        startExercise();
    });

    nextButton.textContent = T.next;
    skipButton.textContent = T.skip;
    if (!config.items.length) {
        statusLine.textContent = '';
        input.disabled = true;
        return;
    }
    startExercise();
})();
