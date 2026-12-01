"""Template helpers for search: JSON-LD blocks, blog titles and headings."""
import re

from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

from typingApp.seo import SITE, as_script, breadcrumb_json, web_app_json

register = template.Library()

SUFFIX = ' | TapTapTyping'
BRAND_TAIL = re.compile(r'\s*[-–—|:]*\s*(taptaptyping(\.com)?|taptyping|taptaptype|taptpatyping|taptaptypi\w*)\s*(in\s+\d{4})?\s*$', re.I)


@register.simple_tag(takes_context=True)
def jsonld_webapp(context, name, description):
    request = context['request']
    return as_script(web_app_json(name, SITE + request.path, strip_tags(description)))


@register.simple_tag
def jsonld_breadcrumb(*parts):
    """Pairs of name, url. Pass '' as the last url for the current page."""
    crumbs = [(parts[i], parts[i + 1] or None) for i in range(0, len(parts) - 1, 2)]
    return as_script(breadcrumb_json(crumbs))


@register.simple_tag
def jsonld(data):
    return as_script(data)


@register.filter
def seo_title(post):
    """A title under 60 characters: the SEO title or the post title, without a brand
    tail, with ' | TapTapTyping' only when it fits."""
    base = (post.seo_title or post.title or '').strip()
    if len(base) > 60 and post.title and len(post.title.strip()) < len(base):
        base = post.title.strip()
    base = BRAND_TAIL.sub('', base).strip(' -–—|:')
    if len(base) + len(SUFFIX) <= 60:
        return base + SUFFIX
    if len(base) <= 60:
        return base
    cut = base[:60].rsplit(' ', 1)[0]
    return cut.rstrip(' ,:;-–—|&')


@register.filter
def seo_description(post):
    text = post.meta_description or strip_tags(post.content or '')
    text = ' '.join(text.split())
    if len(text) <= 155:
        return text
    return text[:155].rsplit(' ', 1)[0].rstrip(' ,;:-') + '…'


@register.filter
def demote_h1(html):
    """Post bodies sometimes start with their own <h1>; the page already has one."""
    return mark_safe(re.sub(r'<(/?)h1(\b[^>]*)>', r'<\1h2\2>', html or '', flags=re.I))
