import requests
from bs4 import BeautifulSoup
from engine.base_collector import BaseCollector

class OneMgCollector(BaseCollector):

    def __init__(self):
        super().__init__("1mg")
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    def collect(self, keywords, max_posts=20):
        posts = []

        for keyword in keywords:
            try:
                url = f"https://www.1mg.com/search/all?name={keyword.replace(' ', '+')}"
                response = requests.get(url, headers=self.headers, timeout=10)
                soup = BeautifulSoup(response.text, "html.parser")

                # Grab drug cards from search results
                cards = soup.find_all("div", class_="style__product-description___1Yf4d")[:max_posts]

                for card in cards:
                    title_tag = card.find("div", class_="style__pro-title___3zxNC")
                    title = title_tag.text.strip() if title_tag else keyword

                    posts.append(self.make_post(
                        title=f"1mg listing: {title}",
                        body=f"Drug search result for {keyword} on 1mg",
                        url=url
                    ))

                # Also try reviews page
                review_url = f"https://www.1mg.com/drugs-all-medicines?searchQuery={keyword}"
                posts.append(self.make_post(
                    title=f"1mg review search: {keyword}",
                    body=f"Patient reviews for {keyword}",
                    url=review_url
                ))

                print(f"✅ 1mg: found {len(cards)} results for '{keyword}'")

            except Exception as e:
                print(f"❌ 1mg error for '{keyword}': {e}")

        return posts
    