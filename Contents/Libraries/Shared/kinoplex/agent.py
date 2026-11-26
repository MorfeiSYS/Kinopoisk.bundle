# -*- coding: utf-8 -*-
from kinoplex.sources import SourceBase
from kinoplex.scoring import Scoring


class KinoPlex(object):
    def __init__(self):
        super(KinoPlex, self).__init__()
        self.trace('%s init', self.__class__.__name__)
        self.score = Scoring(self)
        self.sources = [src(self) for src in SourceBase.getAll()]

    def fire(self, event, *args, **kwargs):
        self.trace('fired %s with params: %s', event, args)
        for s in self.sources:
            try:
                getattr(s, event)(*args, **kwargs)
            except Exception, e:
                self.api.Log.Error(
                    'Source %s failed on %s: %s', type(s).__name__, event, e, exc_info=True
                )
                if event != 'update':
                    raise

    def quick_search(self, results, media, lang, manual, primary):
        self.trace('perform quick search on filename %s', media.filename)
