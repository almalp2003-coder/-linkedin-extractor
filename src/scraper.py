import requests

TIME_FILTERS = {
    "Last 1 month":  "qdr:m",
    "Last 3 months": "qdr:m3",
    "Last 6 months": "qdr:m6",
    "Last 1 year":   "qdr:y",
}

def build_search_queries(person_name, company_name):
    return [
        { "q": f'site:linkedin.com/posts "{person_name}"',                      "source": "Person"  },
        { "q": f'site:linkedin.com/posts "{company_name}"',                     "source": "Company" },
        { "q": f'site:linkedin.com "{person_name}" "{company_name}"',           "source": "Person"  },
    ]

def call_serpapi(api_key, search_text, time_filter, how_many):
    response = requests.get(
        "https://serpapi.com/search",
        params={
            "api_key": api_key,
            "engine":  "google",
            "q":       search_text,
            "tbs":     time_filter,
            "num":     how_many,
            "hl":      "en",
            "gl":      "us",
        },
        timeout=30
    )
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise ValueError(f"SerpAPI said: {data['error']}")
    return data.get("organic_results", [])

def clean_one_result(raw_result, source_label):
    return {
        "title":    raw_result.get("title",   "No title"),
        "snippet":  raw_result.get("snippet", "No preview available"),
        "link":     raw_result.get("link",    ""),
        "date":     raw_result.get("date",    ""),
        "source":   source_label,
        "platform": "LinkedIn",
    }

def search_linkedin_posts(api_key, person_name, company_name, time_range, how_many):
    time_filter  = TIME_FILTERS.get(time_range, "qdr:m6")
    queries      = build_search_queries(person_name, company_name)
    all_posts    = []
    already_seen = set()

    for query in queries:
        try:
            raw_results = call_serpapi(api_key, query["q"], time_filter, how_many)
            for result in raw_results:
                link = result.get("link", "")
                if "linkedin.com" not in link:
                    continue
                if link in already_seen:
                    continue
                already_seen.add(link)
                all_posts.append(clean_one_result(result, query["source"]))

        except requests.exceptions.HTTPError as error:
            code = error.response.status_code if error.response else "unknown"
            if code == 401:
                raise ValueError("Invalid SerpAPI key — double-check it at serpapi.com.")
            elif code == 429:
                raise ValueError("Rate limit hit — wait a minute and try again.")
            else:
                raise ValueError(f"SerpAPI error {code}")
        except requests.exceptions.ConnectionError:
            raise ValueError("No internet connection. Check your Wi-Fi.")
        except Exception as error:
            raise ValueError(f"Unexpected error: {error}")

    return all_posts
