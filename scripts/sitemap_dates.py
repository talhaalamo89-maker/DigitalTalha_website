"""Sitemap <lastmod> dates taken from the Git history of each page's own content.

Only the content files that hold a page's main copy are counted, so shared
layout, navigation, footer or build-code changes do not move every date at once
(search engines ignore lastmod values that change without a real content edit).
Without full Git history, such as a shallow CI checkout, dates are left out.
"""
import json
import subprocess

from cms_content import ROOT

# Extra content files whose edits change a page's main content.
EXTRA = {
    '/': ['content/pages/profile.json', 'content/pages/process.json', 'content/pages/services-overview.json',
          'content/services.json', 'content/services', 'content/pages/campaign-card.json'],
    '/about/': ['content/pages/profile.json'],
    '/services/': ['content/pages/services-overview.json', 'content/services.json', 'content/services'],
    '/google-ads/': ['content/services/search.json'],
    '/meta-ads/': ['content/services/social.json'],
    '/seo/': ['content/services/seo.json'],
    '/website-creation/': ['content/services/website.json', 'content/website-service.json'],
    '/digital-marketing-for-clinics-hospitals/': ['content/hospital-project.json'],
    '/projects/': ['content/hospital-project.json', 'content/pages/campaign-card.json'],
    '/projects/glisan-akbari-hospital/': ['content/hospital-project.json', 'content/pages/hospital-copy.json'],
    '/how-to-build-a-meta-lead-generation-campaign-from-setup-to-optimization/': ['content/pages/campaign-page.json'],
    '/blog/': ['content/posts'],
}


def _git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def full_history():
    try:
        return _git('rev-parse', '--is-shallow-repository') == 'false'
    except (OSError, subprocess.CalledProcessError):
        return False


def sources(route):
    keys = json.loads((ROOT / 'content/seo.json').read_text())
    if route.startswith('/blog/') and route != '/blog/':
        return [f'content/posts/{route.strip("/").split("/")[-1]}.json']
    key = keys[route]
    files = [f'content/seo/{key}.json', f'content/pages/{key}.json', *EXTRA.get(route, [])]
    return [f for f in files if (ROOT / f).exists()]


def lastmod(routes):
    """Return {route: 'YYYY-MM-DD'} for routes with committed content, or {} without full history."""
    if not full_history():
        return {}
    dates = {}
    for route in routes:
        files = sources(route)
        day = _git('log', '-1', '--format=%cs', '--', *files) if files else ''
        if day:
            dates[route] = day
    return dates
