from engine.base_collector import BaseCollector

class RedditCollector(BaseCollector):

    def __init__(self):
        super().__init__("Reddit")

    def collect(self, keywords, max_posts=50):
        posts = []

        # Mock data that simulates real Reddit posts
        mock_posts = [
            {
                "title": "Metformin side effects after 2 months",
                "body": "Taking metformin for 2 months, occasional mild nausea, nothing serious. Anyone else experienced this?",
                "url": "https://reddit.com/r/india/mock1"
            },
            {
                "title": "Augmentin causing rash",
                "body": "Augmentin ke baad rash aur saans lene mein takleef, doctor ke paas jana pada",
                "url": "https://reddit.com/r/AskIndia/mock2"
            },
            {
                "title": "Combiflam se side effects",
                "body": "Combiflam se nausea aur chakkar aa rahe hain, koi solution?",
                "url": "https://reddit.com/r/india/mock3"
            },
            {
                "title": "Dolo 650 overuse warning",
                "body": "I have been taking Dolo 650 daily for fever, is it safe long term?",
                "url": "https://reddit.com/r/medicine/mock4"
            },
            {
                "title": "Augmentin allergy reaction",
                "body": "Severe breathing difficulty after taking Augmentin 625, went to emergency",
                "url": "https://reddit.com/r/IndianHealthcare/mock5"
            }
        ]

        for keyword in keywords:
            for mock in mock_posts:
                if keyword.lower() in mock["title"].lower() or keyword.lower() in mock["body"].lower():
                    posts.append(self.make_post(
                        title=mock["title"],
                        body=mock["body"],
                        url=mock["url"]
                    ))

        # Always return at least some posts for demo
        if not posts:
            posts.append(self.make_post(
                title=f"Reddit discussion: {keywords[0]}",
                body=f"Users discussing {keywords[0]} side effects on Reddit India",
                url="https://reddit.com/r/india/mock"
            ))

        print(f"✅ Reddit (mock): {len(posts)} posts collected")
        return posts