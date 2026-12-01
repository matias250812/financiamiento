import feedparser

RSS_FEEDS = [

    "https://www.nature.com/nature.rss",

    "https://www.sciencedaily.com/rss/top/science.xml",

    "https://hnrss.org/frontpage"

]


def obtener_rss():

    resultados = []

    for url in RSS_FEEDS:

        feed = feedparser.parse(url)

        print("FEED:", url)
        print("ENTRADAS:", len(feed.entries))

        for entry in feed.entries[:2]:

            resultados.append({

                "titulo": entry.title,

                "link": entry.link,

                "fecha": entry.get("published", "Sin fecha"),

                "summary": entry.get("summary", "")

            })

    return resultados