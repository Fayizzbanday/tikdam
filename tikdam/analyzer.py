import re
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone


class IntelligenceReport:
    def __init__(self):
        self.profile = {}
        self.contacts = {}
        self.activity = {}
        self.locations = []
        self.hashtags = []
        self.mentions = []
        self.media_stats = {}
        self.top_posts = []

    def to_dict(self):
        return {
            "profile": self.profile,
            "contacts": self.contacts,
            "activity": self.activity,
            "locations": self.locations,
            "hashtags": self.hashtags,
            "mentions": self.mentions,
            "media_stats": self.media_stats,
            "top_posts": self.top_posts,
        }


class ContactExtractor:
    EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
    PHONE_REGEX = re.compile(r'(?:\+?(\d{1,3}))?[-. (]*(\d{3})[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?')
    WHATSAPP_REGEX = re.compile(r'(?:wa\.me/|whatsapp:?\s*)(\+?\d+)', re.IGNORECASE)
    TELEGRAM_REGEX = re.compile(r'(?:t\.me/|telegram:?\s*@?)([a-zA-Z0-9_]+)', re.IGNORECASE)

    @classmethod
    def extract(cls, user_data):
        contacts = {
            "public_email": user_data.get("public_email") or user_data.get("business_email") or None,
            "public_phone": user_data.get("contact_phone_number") or user_data.get("public_phone_number") or user_data.get("business_phone_number") or None,
            "is_business": bool(user_data.get("is_business") or user_data.get("is_professional_account") or user_data.get("is_business_account")),
            "business_category": user_data.get("category") or user_data.get("business_category_name") or user_data.get("category_name") or None,
            "bio_emails": [],
            "bio_phones": [],
            "whatsapp": [],
            "telegram": [],
            "external_links": [],
        }

        bio = user_data.get("biography", "") or ""
        if bio:
            contacts["bio_emails"] = list(set(cls.EMAIL_REGEX.findall(bio)))

            phones = cls.PHONE_REGEX.findall(bio)
            if phones:
                contacts["bio_phones"] = ["".join(p) for p in phones]

            contacts["whatsapp"] = list(set(cls.WHATSAPP_REGEX.findall(bio)))
            contacts["telegram"] = list(set(cls.TELEGRAM_REGEX.findall(bio)))

        for link in (user_data.get("bio_links") or []):
            url = link.get("url") or link.get("link_url") or ""
            title = link.get("title") or "External Link"
            if url:
                contacts["external_links"].append({"title": title, "url": url})

        if user_data.get("external_url"):
            ext_url = user_data["external_url"]
            if not any(l["url"] == ext_url for l in contacts["external_links"]):
                contacts["external_links"].append({"title": "Website", "url": ext_url})

        return contacts


class TimelineAnalyzer:
    DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    @classmethod
    def analyze(cls, timestamps):
        if not timestamps:
            return {
                "total_posts_analyzed": 0,
                "first_post_date": None,
                "latest_post_date": None,
                "hourly_distribution": {h: 0 for h in range(24)},
                "weekday_distribution": {d: 0 for d in cls.DAYS},
                "peak_hours_utc": [],
                "peak_weekdays": [],
            }

        hourly = defaultdict(int)
        weekday = defaultdict(int)
        dts = []

        for ts in timestamps:
            dt = datetime.fromtimestamp(ts, tz=timezone.utc)
            dts.append(dt)
            hourly[dt.hour] += 1
            weekday[cls.DAYS[dt.weekday()]] += 1

        dts.sort()

        sorted_hours = sorted(hourly.items(), key=lambda x: x[1], reverse=True)
        peak_hours = [f"{h:02d}:00 UTC ({cnt} posts)" for h, cnt in sorted_hours[:3] if cnt > 0]

        sorted_days = sorted(weekday.items(), key=lambda x: x[1], reverse=True)
        peak_days = [f"{d} ({cnt} posts)" for d, cnt in sorted_days[:2] if cnt > 0]

        return {
            "total_posts_analyzed": len(timestamps),
            "first_post_date": dts[0].strftime("%Y-%m-%d %H:%M:%S UTC"),
            "latest_post_date": dts[-1].strftime("%Y-%m-%d %H:%M:%S UTC"),
            "hourly_distribution": {h: hourly[h] for h in range(24)},
            "weekday_distribution": {d: weekday[d] for d in cls.DAYS},
            "peak_hours_utc": peak_hours,
            "peak_weekdays": peak_days,
        }


class GeoAnalyzer:
    @classmethod
    def analyze(cls, posts):
        locations = []
        for post in posts:
            loc = post.get("location")
            if not loc:
                continue

            name = loc.get("name") or "Unknown Location"
            lat = loc.get("lat") or loc.get("latitude")
            lng = loc.get("lng") or loc.get("longitude")
            coords = post.get("coordinates") or {}
            if lat is None:
                lat = coords.get("latitude")
            if lng is None:
                lng = coords.get("longitude")
            shortcode = post.get("code") or post.get("shortcode") or ""
            timestamp = post.get("taken_at") or post.get("taken_at_timestamp")
            cap = post.get("caption")
            caption = (cap or {}).get("text", "") if isinstance(cap, dict) else str(cap or "")
            if not caption:
                for key in ("edge_media_to_caption", "captions"):
                    edges = (post.get(key) or {}).get("edges") or []
                    if edges:
                        caption = (edges[0].get("node") or {}).get("text") or ""
                        break

            locations.append({
                "name": name,
                "lat": float(lat) if lat is not None else None,
                "lng": float(lng) if lng is not None else None,
                "post_code": shortcode,
                "date": datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%d") if timestamp else None,
                "snippet": (caption[:80] + "...") if len(caption) > 80 else caption,
            })
        return locations


class ContentAnalyzer:
    HASHTAG_REGEX = re.compile(r'#([a-zA-Z0-9_\u00c0-\u024f]+)')
    MENTION_REGEX = re.compile(r'@([a-zA-Z0-9_.]+)')

    @classmethod
    def analyze(cls, posts):
        hashtag_counter = Counter()
        mention_counter = Counter()

        media_types = {"Photo": 0, "Video / Reel": 0, "Carousel": 0}
        total_likes = 0
        total_comments = 0
        enriched_posts = []

        for p in posts:
            caption_text = ""
            cap = p.get("caption")
            if isinstance(cap, dict):
                caption_text = cap.get("text") or ""
            elif isinstance(cap, str):
                caption_text = cap
            if not caption_text:
                for key in ("edge_media_to_caption", "captions"):
                    edges = (p.get(key) or {}).get("edges") or []
                    if edges:
                        caption_text = (edges[0].get("node") or {}).get("text") or ""
                        break

            tags = cls.HASHTAG_REGEX.findall(caption_text.lower())
            hashtag_counter.update(tags)

            raw_mentions = cls.MENTION_REGEX.findall(caption_text.lower())
            cleaned_mentions = [m.rstrip('.!,;:') for m in raw_mentions if m.rstrip('.!,;:')]
            mention_counter.update(cleaned_mentions)

            usertags = p.get("usertags") or {}
            for item in (usertags.get("in") or []):
                uname = (item.get("user") or {}).get("username")
                if uname:
                    mention_counter[uname.lower()] += 1

            tagged = (p.get("edge_media_to_tagged_user") or {}).get("edges") or []
            for item in tagged:
                uname = ((item.get("node") or {}).get("user") or {}).get("username")
                if uname:
                    mention_counter[uname.lower()] += 1

            m_type = p.get("media_type")
            if m_type is None:
                m_type = {"GraphImage": 1, "GraphVideo": 2, "GraphSidecar": 8}.get(p.get("__typename"))
            if m_type == 1:
                media_types["Photo"] += 1
            elif m_type == 2:
                media_types["Video / Reel"] += 1
            elif m_type == 8:
                media_types["Carousel"] += 1
            elif p.get("is_video"):
                media_types["Video / Reel"] += 1
            else:
                media_types["Photo"] += 1

            likes = p.get("like_count") or (p.get("edge_liked_by") or {}).get("count") or (p.get("edge_media_preview_like") or {}).get("count") or 0
            comments = p.get("comment_count") or (p.get("edge_media_to_comment") or {}).get("count") or 0
            total_likes += likes
            total_comments += comments

            taken_at = p.get("taken_at") or p.get("taken_at_timestamp")
            enriched_posts.append({
                "id": str(p.get("id") or p.get("pk") or ""),
                "code": p.get("code") or p.get("shortcode") or "",
                "likes": likes,
                "comments": comments,
                "taken_at": taken_at,
                "date": datetime.fromtimestamp(taken_at, tz=timezone.utc).strftime("%Y-%m-%d %H:%M") if taken_at else "N/A",
                "caption": caption_text[:120],
                "type": "Video" if (m_type == 2 or p.get("is_video")) else ("Carousel" if m_type == 8 else "Photo"),
            })

        post_count = len(posts)
        avg_likes = round(total_likes / post_count, 1) if post_count else 0
        avg_comments = round(total_comments / post_count, 1) if post_count else 0

        enriched_posts.sort(key=lambda x: (x["likes"] + x["comments"]), reverse=True)
        top_posts = enriched_posts[:5]

        media_stats = {
            "total_posts": post_count,
            "format_breakdown": media_types,
            "total_likes": total_likes,
            "total_comments": total_comments,
            "avg_likes_per_post": avg_likes,
            "avg_comments_per_post": avg_comments,
        }

        return hashtag_counter.most_common(15), mention_counter.most_common(15), media_stats, top_posts


class ProfileAnalyzer:
    @classmethod
    def analyze_payload(cls, data):
        report = IntelligenceReport()

        user_data = {}
        posts = []

        if "user" in data and isinstance(data["user"], dict):
            user_data = data["user"]
            posts = data.get("items") or data.get("feed_items") or []
        elif "data" in data and "user" in data["data"]:
            user_data = data["data"]["user"]
            edge = user_data.get("edge_owner_to_timeline_media", {})
            for e in edge.get("edges", []):
                node = e.get("node")
                if node:
                    posts.append(node)
        elif "username" in data:
            user_data = data
            posts = data.get("items") or []

        report.profile = {
            "pk": user_data.get("pk") or user_data.get("id"),
            "username": user_data.get("username", "Unknown"),
            "full_name": user_data.get("full_name", ""),
            "biography": user_data.get("biography", ""),
            "external_url": user_data.get("external_url"),
            "profile_pic_url": user_data.get("profile_pic_url_hd") or user_data.get("profile_pic_url"),
            "is_verified": bool(user_data.get("is_verified")),
            "is_private": bool(user_data.get("is_private")),
            "follower_count": user_data.get("follower_count") or (user_data.get("edge_followed_by") or {}).get("count") or 0,
            "following_count": user_data.get("following_count") or (user_data.get("edge_follow") or {}).get("count") or 0,
            "media_count": user_data.get("media_count") or (user_data.get("edge_owner_to_timeline_media") or {}).get("count") or len(posts),
        }

        report.contacts = ContactExtractor.extract(user_data)

        timestamps = [p.get("taken_at") or p.get("taken_at_timestamp") for p in posts if (p.get("taken_at") or p.get("taken_at_timestamp"))]
        report.activity = TimelineAnalyzer.analyze(timestamps)

        report.locations = GeoAnalyzer.analyze(posts)

        ht, mt, m_stats, top_p = ContentAnalyzer.analyze(posts)
        report.hashtags = ht
        report.mentions = mt
        report.media_stats = m_stats
        report.top_posts = top_p

        return report

    @classmethod
    def parse_har_file(cls, har_path):
        with open(har_path, "r", encoding="utf-8", errors="ignore") as f:
            har_data = json.load(f)

        entries = har_data.get("log", {}).get("entries", [])
        combined_posts = []
        best_user = {}

        for entry in entries:
            resp_content = entry.get("response", {}).get("content", {})
            mime_type = resp_content.get("mimeType", "")
            text = resp_content.get("text", "")

            if not text or "json" not in mime_type:
                continue

            try:
                parsed = json.loads(text)
            except Exception:
                continue

            if not isinstance(parsed, dict):
                continue

            if "user" in parsed and isinstance(parsed["user"], dict):
                if not best_user or len(parsed["user"].keys()) > len(best_user.keys()):
                    best_user = parsed["user"]
                if parsed.get("items"):
                    combined_posts.extend(parsed["items"])
            elif "data" in parsed and "user" in parsed.get("data", {}):
                u = parsed["data"]["user"]
                if not best_user or len(u.keys()) > len(best_user.keys()):
                    best_user = u
                edges = u.get("edge_owner_to_timeline_media", {}).get("edges", [])
                for e in edges:
                    if e.get("node"):
                        combined_posts.append(e["node"])

        if best_user:
            return cls.analyze_payload({"user": best_user, "items": combined_posts})

        return None
