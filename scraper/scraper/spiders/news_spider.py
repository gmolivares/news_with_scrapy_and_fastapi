import scrapy
import json
from urllib.parse import urljoin
from scraper.items import ScraperItem 

class CointelegraphSpider(scrapy.Spider):
    name = 'cointelegraph'
    allowed_domains = ['es.cointelegraph.com', 'conpletus.cointelegraph.com']
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False,  # Desactivar robots.txt ya que está bloqueando
        'DOWNLOAD_DELAY': 2,  # Esperar 2 segundos entre peticiones
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        'RETRY_TIMES': 3,  # Reintentar peticiones fallidas
        'DEFAULT_REQUEST_HEADERS': {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
            'Cache-Control': 'max-age=0',
            'Priority': 'u=0, i',
            'Sec-Ch-Ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
        }
    }

    def start_requests(self):
        # Solicitud inicial con headers personalizados
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
            'Cache-Control': 'max-age=0',
            'Priority': 'u=0, i',
            'Sec-Ch-Ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'Referer': 'https://es.cointelegraph.com/',
        }
        
        yield scrapy.Request(
            url='https://es.cointelegraph.com/tags/bitcoin',
            headers=headers,
            callback=self.parse
        )

    def parse(self, response):
        # Primero extraemos las noticias de la página inicial
        #noticias = response.xpath('//*[@id="__layout"]/div/div[2]/div[4]/main/div/div/div[3]/div/div[2]/ul[1]/li')
        #for noticia in noticias:
        #    item = ScraperItem()
        #    item['name'] = noticia.xpath('.//span[contains(@class, "post-card__title")]/text()').get()
        #    item['url'] = urljoin('https://es.cointelegraph.com', noticia.xpath('.//a/@href').get())
        #    item['price'] = None  # O puedes omitir este campo
        #    yield item

        # Preparamos solicitudes POST para los siguientes lotes
        graphql_headers = {
            'accept': 'application/graphql-response+json, application/graphql+json, application/json, text/event-stream, multipart/mixed',
            'accept-language': 'es-ES,es;q=0.9,en;q=0.8',
            'content-type': 'application/json',
            'priority': 'u=1, i',
            'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-site',
            'referer': 'https://es.cointelegraph.com/',
        }

        graphql_query = """
        query TagPageQuery($short: String, $slug: String!, $order: String, $offset: Int!, $length: Int!) {
          locale(short: $short) {
            tag(slug: $slug) {
              id
              slug
              avatar
              createdAt
              updatedAt
              redirectRelativeUrl
              hidden
              alternates {
                short
                domain
                id
                code
                __typename
              }
              tagTranslates {
                id
                title
                metaTitle
                pageTitle
                description
                metaDescription
                keywords
                microdata {
                  id
                  legalName
                  alternateName
                  sameAs
                  type
                  __typename
                }
                __typename
              }
              posts(order: $order, offset: $offset, length: $length) {
                data {
                  id
                  slug
                  views
                  postTranslate {
                    id
                    title
                    avatar
                    published
                    publishedHumanFormat
                    leadText
                    author {
                      id
                      slug
                      authorTranslates {
                        id
                        name
                        __typename
                      }
                      __typename
                    }
                    __typename
                  }
                  category {
                    id
                    slug
                    __typename
                  }
                  author {
                    id
                    slug
                    authorTranslates {
                      id
                      name
                      __typename
                    }
                    __typename
                  }
                  postBadge {
                    id
                    label
                    postBadgeTranslates {
                      id
                      title
                      __typename
                    }
                    __typename
                  }
                  showShares
                  showStats
                  __typename
                }
                postsCount
                __typename
              }
              __typename
            }
            __typename
          }
        }
        """

        # Solicitamos 100 noticias (7 solicitudes de 15 noticias c/u)
        for offset in range(0, 200, 15):
            variables = {
                "cacheTimeInMS": 300000,
                "length": 15,
                "offset": offset,
                "order": "postPublishedTime",
                "short": "es",
                "slug": "bitcoin"
            }
            
            body = json.dumps({
                "operationName": "TagPageQuery",
                "query": graphql_query,
                "variables": variables
            })

            yield scrapy.Request(
                url='https://conpletus.cointelegraph.com/v1/',
                method='POST',
                headers=graphql_headers,
                body=body,
                callback=self.parse_api,
                dont_filter=True  # Permitir solicitudes duplicadas
            )

    def parse_api(self, response):
        try:
            datos = json.loads(response.text)
            posts = datos['data']['locale']['tag']['posts']['data']
            
            for post in posts:
                item = ScraperItem()
                item['title'] = post['postTranslate']['title']
                item['url'] = f"https://es.cointelegraph.com/news/{post['slug']}"
                item['img'] = post['postTranslate']['avatar']
                item['date_published'] = post['postTranslate']['publishedHumanFormat']
                item['description'] = post['postTranslate']['leadText']
                yield item
        except Exception as e:
            self.logger.error(f"Error al procesar respuesta de la API: {e}")