import scrapy
import hashlib
import gzip
import os
import json
import jmespath
from rich import print
from ..items import AmazonSeriesItem

class SeriesScraperSpider(scrapy.Spider):
    name = "series_scraper"
    allowed_domains = ["primevideo.com"]
    start_urls = ["https://www.primevideo.com/region/eu/detail/0TPA7F48GEJVGD8KKM1NC6QQ9Q"]

    series_data=[]
    def parse(self, response):
        folder = rf"C:\websites_pages\amazon_series"
        os.makedirs(folder, exist_ok=True)

        file_hash=hashlib.sha256(response.url.encode("utf-8")).hexdigest()
        with gzip.open(rf"C:\websites_pages\amazon_series\{file_hash}.html.gz","wb") as f:
            f.write(response.body)

        with open(rf"C:\python_training\amazon_series\amazon_spider_noir.json","r",encoding='utf-8') as f:
            data=json.load(f)

        
        print(data)

        base_url="https://www.primevideo.com"

        pageTitleId=jmespath.search("init.preparations.body.atf.state.pageTitleId",data)

        series_id_data=jmespath.search(f"init.path",data)
        series_id=series_id_data.split("/")[-1]
        series_url=response.url

        # print("pagetitleid",pageTitleId)

        title = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".parentTitle',data)
        synopsis = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".synopsis',data)
        genres = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".genres[*].text',data)
        audio_languages=jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".audioTracks[*]',data)
        subtitles=jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".subtitles[*]',data)
        release_year=jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".releaseYear',data)
        imdb_rating=jmespath.search(f'init.preparations.body.atf.state.imdb."{pageTitleId}".score',data)
        ranking=jmespath.search(f'init.preparations.body.atf.state.action.atf."{pageTitleId}".messages.highValueMessage.dvMessage.string',data)
        is_new_series=jmespath.search(f'init.preparations.body.atf.state.action.atf."{pageTitleId}".messages.titleMetadataBadge.dvMessage.string',data)
        is_new_series = bool(is_new_series)

        total_seasons_count = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".seasonNumber',data)

        directors = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".contributors.directors[*].name',data)
        producers = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".contributors.producers[*].name',data) 
        cast = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".contributors.cast[*].name',data) 
        studio = jmespath.search(f'init.preparations.body.atf.state.detail.headerDetail."{pageTitleId}".studios[*]',data)

        contentDescriptors=jmespath.search(f'init.preparations.body.btf.state.metadata."{pageTitleId}".contentDescriptors[*]',data)
        contentWarnings=jmespath.search(f'init.preparations.body.btf.state.metadata."{pageTitleId}".contentWarnings[*]',data)
        content_advisory = contentDescriptors + contentWarnings

        total_episodes_count = jmespath.search(f'init.preparations.body.atf.state.metadata."{pageTitleId}".episodeCount',data)
      
        gtiId=jmespath.search(f'init.preparations.body.btf.state.detail.detail',data)
        gtiKey=list(gtiId.keys())

        season_key=gtiKey[-1]

        print("season_key",season_key)
        season_label = jmespath.search(f'init.preparations.body.atf.state.seasons."{season_key}"[0].displayName', data)
        # print("gtikey",gtiKey)
        episodes = []
        for ep_gtiKey in gtiId.keys():
        
            episode_number=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".episodeNumber',data)
            if episode_number is None:
                continue 

            episode_title=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".title',data)
        
            gti_url_part=ep_gtiKey.split(".")[-1]
            episode_url=base_url+"/region/eu/detail/"+gti_url_part
            episode_synopsis=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".synopsis',data)
            episode_content_rating=jmespath.search(f'init.preparations.body.btf.state.metadata."{ep_gtiKey}".maturityRating.displayText',data)
            episode_duration=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".runtime',data)
            episode_release_date=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".releaseDate',data)
            episode_thumbnail_url=jmespath.search(f'init.preparations.body.btf.state.detail.detail."{ep_gtiKey}".images.covershot',data)

            episodes.append({
                "episode_number": episode_number,
                "episode_title": episode_title,
                "episode_url": episode_url,
                "thumbnail_url": episode_thumbnail_url,
                "synopsis": episode_synopsis,
                "content_rating": episode_content_rating,
                "duration": episode_duration,
                "release_date": episode_release_date
            })

        trailer_entities = jmespath.search(f'init.preparations.body.btf.state.containers."{pageTitleId}"[0].entities[*]', data)
        trailers_and_bonus = []
        for entity in trailer_entities:
            link_url = jmespath.search("link.url", entity)
            trailers_and_bonus.append({
                "title": jmespath.search("displayTitle", entity),
                "video_stream_url": base_url + link_url if link_url else None,
                "thumbnail_url": jmespath.search("images.cover.url", entity),
                "content_rating": jmespath.search("maturityRatingBadge.displayText", entity),
                "duration": jmespath.search("runtime", entity)
            })


        creators_and_cast = {
            "directors": directors,
            "producers": producers,
            "cast": cast,
            "studio": studio,
        }

        seasons={
            "season_label": season_label,            
            "total_episodes_count": total_episodes_count,    
            "episodes": episodes
        }
        
        item=AmazonSeriesItem()

        item["series_id"]=series_id
        item["series_url"]=series_url
        item["title"]=title
        item["is_new_series"]=is_new_series
        item["ranking"]=ranking
        item["synopsis"]=synopsis
        item["genres"]=genres
        item["imdb_rating"]=imdb_rating
        item["release_year"]=release_year

        item["total_seasons_count"]=total_seasons_count

        item["content_advisory"]=content_advisory
        item["audio_languages"]=audio_languages
        item["subtitles"]=subtitles
         
        item["creators_and_cast"]=creators_and_cast
        item["trailers_and_bonus"]=trailers_and_bonus
        item["seasons"]=seasons
       
        self.series_data.append(dict(item))

        yield item
        print(item)

        with open("series_data.json","w",encoding="utf-8") as f:
            json.dump(self.series_data,f,indent=4,ensure_ascii=False)
