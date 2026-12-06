# -*- coding: utf-8 -*-
class SourceBase(object):
    def __init__(self, app):
        self.app = app
        self.api = app.api
        self.l = app.api.Log
        self.c = app.c
        self.source_name = type(self).__name__.replace('Source', '').lower()
        self.conf = self.c[self.source_name]
        self.d('Source "%s" inited', self.source_name)

    @classmethod
    def getAll(cls, *args, **kwargs):
        return [subclass for subclass in cls.__subclasses__()]

    def d(self, *args):
        if self.api.Prefs['trace']:
            args = list(args)
            args[0] = '#### %s' % args[0]
            self.app.trace(*args)

    def search(self, results, media, lang, manual=False, primary=True):
        pass

    def _fetch(self, obj_type, url, headers={'Accept-Encoding': 'gzip'}):
        data = None
        try:
            req = self.api.HTTP.Request(url, headers=headers)
            if req is None:
                self.l.Warn('Request failed for %s', url)
            elif req.status_code != 200:
                self.l.Warn('Request %s returned status %s', url, req.status_code)
            elif not req.content:
                self.l.Warn('Request %s returned empty body', url)
            else:
                data = getattr(self.api, obj_type).ObjectFromString(req.content)
        except Exception:
            self.l.Error('Something goes wrong with request', exc_info=True)
        return data

    def _fetch_json(self, url, headers={'Accept-Encoding': 'gzip'}):
        json = self._fetch('JSON', url, headers)
        if json is None:
            return {}
        if isinstance(json, dict) and json.get('captcha', {}):
            self.l.Warn('Request returned captcha validation')
            return {}
        return json

    def _fetch_xml(self, url, headers={'Accept-Encoding': 'gzip'}):
        return self._fetch('XML', url, headers)