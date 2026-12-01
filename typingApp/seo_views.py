"""Landing pages written for search: the typing test hub, the typing speed chart and the FAQ."""
from django.shortcuts import render

from typingtest.languages import DURATIONS, LANGUAGES

from .seo import SITE

TEST_FAQ = [
    ('How is words per minute (WPM) calculated?',
     'TapTapTyping counts the characters you typed correctly, divides by five (the standard length of a "word" in typing tests, '
     'spaces included) and divides by the minutes the test ran. Mistakes add nothing, so WPM is already a net score.'),
    ('How is accuracy calculated?',
     'Accuracy is the share of your keystrokes that matched the text when you typed them. A character you got wrong and then '
     'corrected still counts as one miss, so accuracy shows how cleanly you type, not only the final text.'),
    ('Which test length should I choose?',
     'A 1 minute test is a quick check. Choose 3 or 5 minutes when you want a steadier number, because one slow word matters '
     'less, and 10 minutes when you are preparing for a job test or want to practise endurance.'),
    ('Do I need an account?',
     'No. Every test works without an account. Sign in only if you want to keep your results, appear on the leaderboard or '
     'take the certificate exam.'),
]

FAQ_ITEMS = [
    ('What is TapTapTyping?',
     'TapTapTyping is a free website for checking and improving your typing: typing tests from 1 to 10 minutes, typing tests in '
     '20 languages, step-by-step English and Bangla typing lessons, typing games, a leaderboard and a certificate exam.'),
    ('Is TapTapTyping free?',
     'Yes. The tests, lessons and games are free, and they work without an account. A free account keeps your results and '
     'lets you take the certificate exam.'),
    ('How is my WPM calculated?', TEST_FAQ[0][1]),
    ('How is accuracy calculated?', TEST_FAQ[1][1]),
    ('What is a good typing speed?',
     'It depends on what you need it for. A large 2018 study of about 168,000 volunteers measured an average of roughly 52 WPM. '
     'See the typing speed chart for levels and what to aim for next.'),
    ('How do I get a typing certificate?',
     'Create a free account and open the certificate page. The exam is a 5 minute typing test that you can take once a day. '
     'After the exam you enter your name and date of birth, and your certificate shows your WPM and accuracy.'),
    ('Can I practise typing in Bangla?',
     'Yes. There is a Bengali typing test and two Bangla lesson courses: one that teaches letters, vowel signs and conjuncts '
     'for phonetic keyboards, and one for building fluency if you already type Bangla.'),
    ('Does TapTapTyping work on phones and tablets?',
     'Yes, the pages work on phones and tablets. Touch typing lessons are designed for a physical keyboard, so a laptop or a '
     'tablet with a keyboard gives the most useful practice.'),
    ('Is my typing saved?',
     'Without an account, nothing is stored on our server; lesson progress stays in your browser. With an account, your '
     'results are saved so you can see your progress. The privacy policy explains what is kept.'),
    ('How do I improve my typing speed?',
     'Learn where each finger rests on the home row, practise accuracy first, and keep sessions short and regular. The lessons '
     'introduce a few keys at a time, and the speed chart page has a step-by-step plan.'),
]

SPEED_FAQ = [
    ('What is the average typing speed?',
     'In a 2018 study of about 168,000 volunteers who took an online typing test, the average was roughly 52 words per minute. '
     'People who volunteer for a typing test may type more than average, so treat this as a rough guide.'),
    ('Is 40 WPM a good typing speed?',
     'Yes, 40 WPM with high accuracy is comfortable for everyday work such as email, reports and chat. If a job posting asks '
     'for a speed, check the number it states and practise with a test of the same length.'),
    ('Should I focus on speed or accuracy?',
     'Accuracy first. Every mistake costs a correction, and habits formed while rushing are hard to unlearn. Once you stay above '
     '95% accuracy, speed comes from steady practice.'),
    ('How long does it take to type faster?',
     'It varies from person to person. Short daily practice, for example 10 to 15 minutes, works better than long sessions '
     'once a week. Take a 3 minute test once a week to see your progress.'),
]

SPEED_LEVELS = [
    ('Under 25 WPM', 'Starting out', 'You are still looking for keys. Learn the home row before anything else.'),
    ('25–39 WPM', 'Developing', 'You know where most keys are. Work on accuracy and stop looking at the keyboard.'),
    ('40–59 WPM', 'Comfortable', 'Fast enough for everyday work. Longer tests will make your speed steadier.'),
    ('60–79 WPM', 'Fast', 'Faster than most people. Practise numbers, capitals and punctuation.'),
    ('80–99 WPM', 'Very fast', 'Keep accuracy above 97% and work on difficult words and symbols.'),
    ('100+ WPM', 'Expert', 'Your limit is reading ahead and staying relaxed, not finding keys.'),
]


def faq_schema(items):
    return {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items],
    }


def typing_test_hub(request):
    english = LANGUAGES[0]
    durations = [{'label': f'{minutes} minute' + ('s' if minutes > 1 else ''), 'path': f'{english.path}/{slug}'}
                 for slug, _, minutes in DURATIONS]
    modes = [
        ('Words', f'{english.path}/words', 'Type a set number of common words.'),
        ('Paragraph', f'{english.path}/paragraph', 'Type full sentences with capitals and punctuation.'),
        ('Numbers', f'{english.path}/numbers', 'Practise digits and symbols for data entry.'),
        ('Your own text', f'{english.path}/custom-text', 'Paste any text and type it.'),
    ]
    return render(request, 'seo/typing_test_hub.html', {
        'durations': durations, 'modes': modes, 'languages': LANGUAGES, 'faq': TEST_FAQ,
        'faq_schema': faq_schema(TEST_FAQ),
    })


def typing_speed_chart(request):
    return render(request, 'seo/typing_speed_chart.html', {
        'levels': SPEED_LEVELS, 'faq': SPEED_FAQ, 'faq_schema': faq_schema(SPEED_FAQ),
        'article_schema': {
            '@context': 'https://schema.org', '@type': 'Article',
            'headline': 'What Is a Good Typing Speed?',
            'mainEntityOfPage': SITE + '/typing-speed-chart/',
            'author': {'@type': 'Organization', 'name': 'TapTapTyping', 'url': SITE + '/about/'},
            'publisher': {'@type': 'Organization', 'name': 'TapTapTyping',
                          'logo': {'@type': 'ImageObject', 'url': SITE + '/static/taptaptyping-logo.jpg'}},
            'datePublished': '2026-12-01', 'dateModified': '2026-12-01',
        },
    })


def faq_page(request):
    return render(request, 'FAQ.html', {'faq': FAQ_ITEMS, 'faq_schema': faq_schema(FAQ_ITEMS)})
