# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
from .items import AmazonSeriesItem
import mysql.connector
import json

class AmazonSeriesPipeline:
    def process_item(self, item, spider):
        if isinstance(item,AmazonSeriesItem):
            conn=mysql.connector.connect(
                user="root",
                host="localhost",
                password="actowiz",
                database=None
            )
            cur=conn.cursor()
            cur.execute("create database if not exists amazon_series_db")
            conn.connect(database="amazon_series_db")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS amazon_series_details (
                    series_id VARCHAR(50) PRIMARY KEY NOT NULL,
                    series_url VARCHAR(500),
                    title VARCHAR(255),
                    synopsis TEXT,
                    genres JSON,
                    content_advisory JSON,
                    audio_languages JSON,
                    subtitles JSON,
                    release_year INT,
                    imdb_rating DECIMAL(3,1),
                    ranking VARCHAR(255),
                    is_new_series BOOLEAN,
                    total_seasons_count INT,
                    creators_and_cast JSON,
                    trailers_and_bonus JSON,
                    seasons JSON
                )
            """)
            cur.execute("""
                INSERT INTO amazon_series_details
                (series_id, series_url, title, synopsis, genres, content_advisory,
                audio_languages, subtitles, release_year, imdb_rating, ranking,
                is_new_series, total_seasons_count, creators_and_cast, trailers_and_bonus, seasons)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                item["series_id"],
                item["series_url"],
                item["title"],
                item["synopsis"],
                json.dumps(item["genres"]),
                json.dumps(item["content_advisory"]),
                json.dumps(item["audio_languages"]),
                json.dumps(item["subtitles"]),
                item["release_year"],
                item["imdb_rating"],
                item["ranking"],
                item["is_new_series"],
                item["total_seasons_count"],
                json.dumps(item["creators_and_cast"]),
                json.dumps(item["trailers_and_bonus"]),
                json.dumps(item["seasons"])
            ))
            conn.commit()
            conn.close()
            return item
        print("data inserted")


