"""
Search metadata for pages that do not set their own: title, meta description, H1, intro,
breadcrumbs and robots, keyed by URL name. Each page targets one keyword group; see
docs/seo/SEO_STRATEGY.md for the keyword map. Base templates read `seo` from the context.
"""
import json

from django.utils.safestring import mark_safe

SITE = 'https://taptaptyping.com'

# Classic one-skill lessons: url name → (clean URL slug, keys taught, short name)
CLASSIC_LESSONS = [
    ('FJ', 'f-and-j-keys', 'F and J', 'the F and J home keys'),
    ('GH', 'g-and-h-keys', 'G and H', 'G and H, reached with the index fingers'),
    ('DK', 'd-and-k-keys', 'D and K', 'D and K, the middle-finger home keys'),
    ('SL', 's-and-l-keys', 'S and L', 'S and L, the ring-finger home keys'),
    ('A', 'a-and-semicolon-keys', 'A and Semicolon', 'A and semicolon, the little-finger home keys'),
    ('homeRowPractice', 'home-row-practice', 'Home Row Practice', 'every home row key: A S D F G H J K L ;'),
    ('RU', 'r-and-u-keys', 'R and U', 'R and U on the top row'),
    ('TY', 't-and-y-keys', 'T and Y', 'T and Y, the index-finger stretch on the top row'),
    ('EI', 'e-and-i-keys', 'E and I', 'E and I, typed with the middle fingers'),
    ('WO', 'w-and-o-keys', 'W and O', 'W and O, typed with the ring fingers'),
    ('QP', 'q-and-p-keys', 'Q and P', 'Q and P, typed with the little fingers'),
    ('topRowPractice', 'top-row-practice', 'Top Row Practice', 'every top row letter: Q W E R T Y U I O P'),
    ('VN', 'v-and-n-keys', 'V and N', 'V and N on the bottom row'),
    ('BB', 'b-and-slash-keys', 'B and Slash', 'B and the slash key'),
    ('CM', 'c-and-m-keys', 'C and M', 'C and M on the bottom row'),
    ('X', 'x-and-comma-keys', 'X and Comma', 'X and the comma key'),
    ('Z', 'z-and-period-keys', 'Z and Period', 'Z and the full stop key'),
    ('BottomRowPractce', 'bottom-row-practice', 'Bottom Row Practice', 'every bottom row key: Z X C V B N M , . /'),
    ('S', 's-key', 'S Key', 'the S key on its own'),
    ('C', 'c-key', 'C Key', 'the C key on its own'),
    ('V', 'v-key', 'V Key', 'the V key on its own'),
    ('ZN', 'z-and-n-keys', 'Z and N', 'Z and N, one key from each hand'),
    ('XM', 'x-and-m-keys', 'X and M', 'X and M, one key from each hand'),
    ('RI', 'r-and-i-keys', 'R and I', 'R and I on the top row'),
    ('EO', 'e-and-o-keys', 'E and O', 'E and O on the top row'),
    ('WP', 'w-and-p-keys', 'W and P', 'W and P on the top row'),
    ('QU', 'q-and-u-keys', 'Q and U', 'Q and U on the top row'),
    ('DL', 'd-and-l-keys', 'D and L', 'D and L on the home row'),
    ('FK', 'f-and-k-keys', 'F and K', 'F and K on the home row'),
    ('AJ', 'a-and-j-keys', 'A and J', 'A and J, one home key from each hand'),
    ('M', 'm-and-comma-keys', 'M and Comma', 'M and the comma key'),
]
# Old lesson URLs, kept as permanent redirects
OLD_LESSON_PATHS = {
    'FJ': 'lession_FJ/', 'GH': 'lession_GH/', 'DK': 'lession_DK/', 'SL': 'lession_SL/', 'A': 'lession_A;/',
    'homeRowPractice': 'lession_homeRowPractice/', 'RU': 'lession_RU/', 'TY': 'lession_TY/', 'EI': 'lession_EI/',
    'WO': 'lession_WO/', 'QP': 'lession_QP/', 'topRowPractice': 'lession_topRowPractice/', 'VN': 'lession_VN/',
    'BB': 'lession_BB/', 'CM': 'lession_CM/', 'X': 'lession_X,/', 'Z': 'lession_Z./',
    'BottomRowPractce': 'lession_BottomRowPractce/', 'S': 'lession_S/', 'C': 'lession_C/', 'V': 'lession_V/',
    'ZN': 'lession_ZN/', 'XM': 'lession_XM/', 'RI': 'lession_RI/', 'EO': 'lession_EO/', 'WP': 'lession_WP/',
    'QU': 'lession_QU/', 'DL': 'lession_DL/', 'FK': 'lession_FK/', 'AJ': 'lession_AJ/', 'M': 'lession_M,/',
}

LESSONS_CRUMB = ('Typing Lessons', '/typing-lessons/')

PAGES = {
    'start_test': {
        'title': 'Free Typing Test – Check Your WPM in 60 Seconds',
        'description': 'Take a free typing test in your browser. See your words per minute and accuracy in 60 seconds, then practise with lessons and games. No sign-up needed.',
    },
    'taptap': {
        'title': 'Typing Speed Test – Free WPM & Accuracy Test | TapTapTyping',
        'description': 'Free typing speed test with 1, 2, 5 and 10 minute timers. Get your WPM, accuracy and a key-by-key breakdown of your mistakes when you finish.',
        'h1': 'Typing Speed Test',
        'intro': 'Pick a time, start typing, and see your words per minute and accuracy when the timer ends.',
        'crumbs': [('Typing Test', '/typing-test/'), ('Typing Speed Test', None)],
        'app': True,
    },
    'typingLession': {
        'title': 'Typing Lessons – Free Key-by-Key Drills | TapTapTyping',
        'description': 'Free typing lessons that teach one key pair at a time: home row, top row and bottom row. Track your best accuracy on every lesson.',
        'crumbs': [('Typing Lessons', None)],
    },
    'FAQ': {
        'title': 'FAQ – WPM, Accuracy & Certificates | TapTapTyping',
        'description': 'Answers about TapTapTyping: how WPM and accuracy are calculated, how to save results, get a certificate and use the typing lessons.',
        'crumbs': [('FAQ', None)],
    },
    'aboutus': {
        'title': 'About TapTapTyping – Free Typing Practice from Dhaka',
        'description': 'TapTapTyping is a free typing test and touch typing practice site built in Dhaka, Bangladesh, for students, job seekers and professionals.',
        'crumbs': [('About', None)],
    },
    'policy': {
        'title': 'Terms of Service and Privacy Policy | TapTapTyping',
        'description': 'The terms for using TapTapTyping and how we collect, use and protect your data, including typing results and account details.',
        'crumbs': [('Terms and Privacy', None)],
    },
    'leaderboard': {
        'title': 'Typing Leaderboard – Top WPM Scores | TapTapTyping',
        'description': 'See the fastest and most accurate typists on TapTapTyping. Sign in, take a typing test and add your own score to the leaderboard.',
        'crumbs': [('Leaderboard', None)],
    },
    'jobs': {
        'title': 'Job Posts | TapTapTyping',
        'description': 'Job posts shared on TapTapTyping.',
        'robots': 'noindex, follow',
    },
    'typing_test_hub': {
        'title': 'Typing Test – 1, 3, 5 & 10 Minute WPM Tests | TapTapTyping',
        'description': 'Choose a free typing test: 1, 2, 3, 5 or 10 minutes, words or paragraphs, numbers, or your own text, in English, Bangla and 18 more languages.',
        'crumbs': [('Typing Test', None)],
        'app': True,
    },
    'typing_speed_chart': {
        'title': 'What Is a Good Typing Speed? WPM Chart by Level',
        'description': 'Average and good typing speeds explained: a WPM chart by level, why accuracy matters more than speed, and a plan to type faster.',
        'crumbs': [('Typing Test', '/typing-test/'), ('Typing Speed Chart', None)],
    },
}

for _name, _slug, _short, _keys in CLASSIC_LESSONS:
    _title = f'{_short} Typing Lesson – Free Touch Typing Practice'
    PAGES[_name] = {
        'title': _title if len(_title) <= 60 else f'{_short} Typing Lesson | TapTapTyping',
        'description': f'Free touch typing lesson for {_keys}. Timed drills with WPM, accuracy and a breakdown of missed keys.',
        'h1': f'{_short} Typing Lesson',
        'intro': f'This lesson practises {_keys}. Keep your fingers on the home row and aim for accuracy first.',
        'crumbs': [LESSONS_CRUMB, (f'{_short}', None)],
    }


def breadcrumb_json(crumbs):
    items = [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}]
    for i, (name, url) in enumerate(crumbs, start=2):
        item = {'@type': 'ListItem', 'position': i, 'name': name}
        if url:
            item['item'] = SITE + url
        items.append(item)
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}


def web_app_json(name, url, description):
    return {
        '@context': 'https://schema.org', '@type': 'WebApplication', 'name': name, 'url': url,
        'description': description, 'applicationCategory': 'EducationalApplication', 'operatingSystem': 'Any',
        'browserRequirements': 'Requires JavaScript', 'isAccessibleForFree': True,
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'publisher': {'@type': 'Organization', 'name': 'TapTapTyping', 'url': SITE + '/'},
    }


def as_script(data):
    """JSON-LD in a script tag. `<` is escaped so text can never close the tag."""
    text = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return mark_safe(f'<script type="application/ld+json">{text}</script>')


def page_seo(request):
    """Context processor: `seo` for the current URL name, with ready JSON-LD."""
    match = getattr(request, 'resolver_match', None)
    data = PAGES.get(match.url_name) if match else None
    if not data:
        return {}
    data = dict(data)
    blocks = []
    if data.get('crumbs'):
        blocks.append(breadcrumb_json(data['crumbs']))
    if data.get('app'):
        blocks.append(web_app_json(data.get('h1') or data['title'].split(' – ')[0], SITE + request.path, data['description']))
    data['jsonld'] = mark_safe(''.join(as_script(b) for b in blocks))
    return {'seo': data}


ORGANIZATION = {
    '@context': 'https://schema.org',
    '@graph': [
        {
            '@type': 'Organization', '@id': SITE + '/#organization', 'name': 'TapTapTyping', 'url': SITE + '/',
            'logo': SITE + '/static/taptaptyping-logo.jpg',
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Dhaka', 'addressCountry': 'BD'},
        },
        {
            '@type': 'WebSite', '@id': SITE + '/#website', 'name': 'TapTapTyping', 'url': SITE + '/',
            'publisher': {'@id': SITE + '/#organization'}, 'inLanguage': 'en',
        },
    ],
}


def site_seo(request):
    """Context processor: sitewide Organization and WebSite JSON-LD."""
    return {'site_jsonld': as_script(ORGANIZATION)}
