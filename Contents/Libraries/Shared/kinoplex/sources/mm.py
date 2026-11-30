from base import SourceBase


class MovieManiaSource(SourceBase):
    def __init__(self, app):
        super(MovieManiaSource, self).__init__(app)

    def _enabled(self):
        try:
            return self.api.Prefs['moviemania_posters'] in (True, 'true', u'true', '1', 1)
        except Exception:
            return False

    def update(self, metadata, media, lang, force=False, periodic=False):
        if not self._enabled():
            return
        self.l('update from MovieManiaSource')
        if not metadata['meta_ids'].get('tmdb'):
            return
        json = None
        try:
            url = self.conf.base % (self.app.agent_type, metadata['meta_ids'].get('tmdb'))
            req = self.api.HTTP.Request(url)
            if not req:
                self.l.Warn('MovieMania request failed for %s', url)
            elif req.status_code == 200:
                json = self.api.JSON.ObjectFromString(req.content)
            elif req.status_code == 404:
                self.l('No data from MovieMania.io')
        except Exception, e:
            self.l.Error(e, exc_info=True)

        if json:
            posters = metadata['covers']['mm'] = {}
            for i, poster in enumerate(json.get('posters', []), 1):
                posters[poster['large']] = (poster['preview'], i, None, 0)
