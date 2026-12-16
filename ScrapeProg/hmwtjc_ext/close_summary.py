"""
Logs one WARNING line when a spider closes with HTTP statuses and download
errors (from Scrapy's stats). LOG_LEVEL is WARNING, so without this a sitemap
step that gets a 403 or a connection error just ends with an empty CSV and no
reason in the run log.
"""
import logging

from scrapy import signals

logger = logging.getLogger(__name__)


class CloseSummary:

    def __init__(self, crawler):
        self.crawler = crawler

    @classmethod
    def from_crawler(cls, crawler):
        ext = cls(crawler)
        crawler.signals.connect(ext.spider_closed, signal=signals.spider_closed)
        return ext

    def spider_closed(self, spider, reason):
        stats = self.crawler.stats.get_stats()
        statuses = {k.rsplit("/", 1)[-1]: v for k, v in stats.items()
                    if k.startswith("downloader/response_status_count/")}
        errors = {k.rsplit("/", 1)[-1].rsplit(".", 1)[-1]: v for k, v in stats.items()
                  if k.startswith("downloader/exception_type_count/")}
        logger.warning(f"{spider.name} closed ({reason}) — items: {stats.get('item_scraped_count', 0)}, "
                       f"statuses: {statuses or 'none'}, download errors: {errors or 'none'}")
