# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class AmazonSeriesItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    series_id=scrapy.Field()
    series_url=scrapy.Field()
    title=scrapy.Field()
    synopsis=scrapy.Field()
    genres=scrapy.Field()
    audio_languages=scrapy.Field()
    subtitles=scrapy.Field()
    release_year=scrapy.Field()
    imdb_rating=scrapy.Field()
    ranking=scrapy.Field()
    is_new_series=scrapy.Field()
    total_seasons_count=scrapy.Field()
    creators_and_cast=scrapy.Field()
    trailers_and_bonus=scrapy.Field()
    seasons=scrapy.Field()
    content_advisory=scrapy.Field()
    
