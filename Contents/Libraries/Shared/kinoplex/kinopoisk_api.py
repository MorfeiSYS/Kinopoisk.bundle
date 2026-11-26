# -*- coding: utf-8 -*-
import time

from kinoplex.const import config, KINOPOISK_DEFAULT_API_KEY

_kp_last_request = 0.0
_kp_warned_no_key = False
_kp_logged_user_key = False


def kinopoisk_api_key(api):
    global _kp_warned_no_key, _kp_logged_user_key
    key = (api.Prefs['api_key'] or '').strip()
    if key:
        if not _kp_logged_user_key and api.Prefs['trace']:
            api.Log('Using Kinopoisk API key from agent preferences')
            _kp_logged_user_key = True
        return key
    if not _kp_warned_no_key:
        api.Log.Warn(
            'Kinopoisk API key not set in agent preferences; using bundled fallback (shared rate limits)'
        )
        _kp_warned_no_key = True
    return KINOPOISK_DEFAULT_API_KEY


def kinopoisk_api_headers(api, base_headers=None):
    headers = dict(base_headers or config.kinopoisk.api.headers)
    headers['X-API-KEY'] = kinopoisk_api_key(api)
    return headers


def kinopoisk_main_headers(api):
    from user_agent import generate_user_agent
    headers = {
        'Referer': 'https://www.kinopoisk.ru',
        'Accept': 'text/html, application/xhtml+xml, image/jxr, */*',
        'Accept-Encoding': 'gzip, deflate',
        'Accept-Language': 'en-US,en;q=0.8,ru;q=0.7,uk;q=0.5,de-DE;q=0.3,de;q=0.2',
        'User-agent': generate_user_agent(),
        'X-Compress': 'null',
        'X-API-KEY': kinopoisk_api_key(api),
        'Upgrade-Insecure-Requests': '1'
    }
    return headers


def kinopoisk_throttle(interval=0.3):
    global _kp_last_request
    now = time.time()
    wait = interval - (now - _kp_last_request)
    if wait > 0:
        time.sleep(wait)
    _kp_last_request = time.time()