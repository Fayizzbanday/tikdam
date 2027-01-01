import json
import html


class TerminalReporter:
    NEON_GREEN = "\033[38;5;82m"
    CYAN = "\033[38;5;51m"
    AMBER = "\033[38;5;220m"
    RED = "\033[38;5;196m"
    GREY = "\033[38;5;244m"
    DARK_GREY = "\033[38;5;238m"
    WHITE = "\033[1;97m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"

    @classmethod
    def print_report(cls, report):
        p = report.get("profile", {})
        c = report.get("contacts", {})
        act = report.get("activity", {})
        locs = report.get("locations", [])
        hts = report.get("hashtags", [])
        mts = report.get("mentions", [])
        m = report.get("media_stats", {})
        top_p = report.get("top_posts", [])

        print(f"\n{cls.NEON_GREEN}")
        print("  ┌─────────────────────────────────────────────────────────────┐")
        print("  │  TIKDAM // INTEL RECON  [v1.0.0]                            │")
        print("  │  AUTOMATED PROFILE RECONNAISSANCE & TARGET INTELLIGENCE     │")
        print("  │  by Fayizzbanday                                            │")
        print("  └─────────────────────────────────────────────────────────────┘")
        print(f"{cls.RESET}")

        verified_tag = f"{cls.CYAN}[VERIFIED]{cls.RESET}" if p.get("is_verified") else f"{cls.GREY}[UNVERIFIED]{cls.RESET}"
        private_tag = f"{cls.AMBER}[PRIVATE]{cls.RESET}" if p.get("is_private") else f"{cls.NEON_GREEN}[PUBLIC]{cls.RESET}"
        
        print(f"{cls.NEON_GREEN}[SYS::TARGET]{cls.RESET} @{cls.WHITE}{p.get('username')}{cls.RESET} {private_tag} {verified_tag}")
        print(f" {cls.DARK_GREY}│{cls.RESET}  Name:        {cls.WHITE}{p.get('full_name') or 'N/A'}{cls.RESET}")
        print(f" {cls.DARK_GREY}│{cls.RESET}  ID / PK:     {cls.GREY}{p.get('pk', 'N/A')}{cls.RESET}")
        print(f" {cls.DARK_GREY}│{cls.RESET}  Metrics:     {cls.CYAN}{p.get('follower_count', 0):,}{cls.RESET} followers {cls.DARK_GREY}:::{cls.RESET} {p.get('following_count', 0):,} following {cls.DARK_GREY}:::{cls.RESET} {p.get('media_count', 0):,} posts")
        if p.get("biography"):
            clean_bio = p.get('biography', '').replace('\n', ' ')
            print(f" {cls.DARK_GREY}└─{cls.RESET} Bio:         {cls.DIM}\"{clean_bio[:95]}{'...' if len(clean_bio) > 95 else ''}\"{cls.RESET}")

        print(f"\n{cls.CYAN}[RECON::CONTACT_FOOTPRINT]{cls.RESET}")
        has_contacts = False

        if c.get("public_email"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Public Business Email: {cls.NEON_GREEN}{c['public_email']}{cls.RESET}")
            has_contacts = True
        if c.get("public_phone"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Public Business Phone: {cls.NEON_GREEN}{c['public_phone']}{cls.RESET}")
            has_contacts = True
        if c.get("is_business"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Classification:        Business/Creator [{c.get('business_category') or 'General'}]")

        if c.get("bio_emails"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Disclosed Bio Email:   {cls.AMBER}{', '.join(c['bio_emails'])}{cls.RESET}")
            has_contacts = True
        if c.get("bio_phones"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Disclosed Bio Phone:   {cls.AMBER}{', '.join(c['bio_phones'])}{cls.RESET}")
            has_contacts = True
        if c.get("whatsapp"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} WhatsApp Endpoint:     {cls.NEON_GREEN}{', '.join(c['whatsapp'])}{cls.RESET}")
            has_contacts = True
        if c.get("telegram"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Telegram Target:       {cls.CYAN}{', '.join(c['telegram'])}{cls.RESET}")
            has_contacts = True

        ext_links = c.get("external_links", [])
        if ext_links:
            for i, l in enumerate(ext_links):
                prefix = "└─" if i == len(ext_links) - 1 else "├─"
                print(f" {cls.DARK_GREY}{prefix}{cls.RESET} Linked Asset:          {l.get('title')}: {cls.CYAN}{l.get('url')}{cls.RESET}")
            has_contacts = True

        if not has_contacts:
            print(f" {cls.DARK_GREY}└─{cls.RESET} {cls.GREY}No public endpoints or disclosed contacts discovered.{cls.RESET}")

        print(f"\n{cls.AMBER}[CHRONO::POSTING_RHYTHM]{cls.RESET}")
        print(f" {cls.DARK_GREY}├─{cls.RESET} Sample Window:   {act.get('first_post_date', 'N/A')} ➔ {act.get('latest_post_date', 'N/A')}")
        if act.get("peak_hours_utc"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Peak Hours UTC:  {cls.WHITE}{', '.join(act['peak_hours_utc'])}{cls.RESET}")
        if act.get("peak_weekdays"):
            print(f" {cls.DARK_GREY}├─{cls.RESET} Dominant Days:   {cls.WHITE}{', '.join(act['peak_weekdays'])}{cls.RESET}")

        hourly = act.get("hourly_distribution", {})
        if any(cnt > 0 for cnt in hourly.values()):
            max_v = max(hourly.values()) or 1
            hist_line = f" {cls.DARK_GREY}└─{cls.RESET} 24h UTC Graph:   {cls.NEON_GREEN}"
            for h in range(24):
                v = hourly.get(h, 0)
                bars = " ▂▃▄▅▆▇█"
                b_idx = int((v / max_v) * (len(bars) - 1)) if v > 0 else 0
                hist_line += bars[b_idx]
            hist_line += f"{cls.RESET} [00h ➔ 23h]"
            print(hist_line)

        print(f"\n{cls.RED}[GEO::LOCATION_FOOTPRINT]{cls.RESET}")
        if locs:
            print(f" {cls.DARK_GREY}├─{cls.RESET} Total Geotags:   {cls.WHITE}{len(locs)}{cls.RESET} points identified")
            for i, loc in enumerate(locs[:5]):
                prefix = "└─" if (i == 4 or i == len(locs) - 1) and len(locs) <= 5 else "├─"
                coords = f"({loc['lat']:.4f}, {loc['lng']:.4f})" if loc.get("lat") and loc.get("lng") else ""
                print(f" {cls.DARK_GREY}{prefix}{cls.RESET} [{loc.get('date')}] {cls.WHITE}{loc.get('name')}{cls.RESET} {cls.DIM}{coords}{cls.RESET}")
            if len(locs) > 5:
                print(f" {cls.DARK_GREY}└─{cls.RESET} {cls.DIM}... +{len(locs) - 5} additional geo-coordinates in dashboard.{cls.RESET}")
        else:
            print(f" {cls.DARK_GREY}└─{cls.RESET} {cls.GREY}No embedded geographic coordinates in captured sample.{cls.RESET}")

        print(f"\n{cls.WHITE}[NET::COLLABORATORS & TAGS]{cls.RESET}")
        if mts:
            mentions_str = " ".join([f"{cls.CYAN}@{u}{cls.RESET}{cls.DARK_GREY}[{cnt}]{cls.RESET}" for u, cnt in mts[:6]])
            print(f" {cls.DARK_GREY}├─{cls.RESET} Top Contacts:    {mentions_str}")
        if hts:
            tags_str = " ".join([f"{cls.GREY}#{t}[{cnt}]{cls.RESET}" for t, cnt in hts[:6]])
            print(f" {cls.DARK_GREY}└─{cls.RESET} Top Hashtags:    {tags_str}")

        print(f"\n{cls.GREY}[STATS::ENGAGEMENT]{cls.RESET}")
        fb = m.get("format_breakdown", {})
        print(f" {cls.DARK_GREY}├─{cls.RESET} Format Matrix:   Photos: {cls.WHITE}{fb.get('Photo', 0)}{cls.RESET} | Videos: {cls.WHITE}{fb.get('Video / Reel', 0)}{cls.RESET} | Carousels: {cls.WHITE}{fb.get('Carousel', 0)}{cls.RESET}")
        print(f" {cls.DARK_GREY}├─{cls.RESET} Engagement Avg:  {cls.NEON_GREEN}{m.get('avg_likes_per_post', 0):,} likes/post{cls.RESET} | {m.get('avg_comments_per_post', 0):,} comments/post")
        if top_p:
            top_post = top_p[0]
            print(f" {cls.DARK_GREY}└─{cls.RESET} Top Performer:   [{top_post.get('type')}] code:{cls.CYAN}{top_post.get('code')}{cls.RESET} - {top_post.get('likes'):,} likes ({top_post.get('date')})")

        print(f"\n{cls.DARK_GREY}─────────────────────────────────────────────────────────────────{cls.RESET}\n")


class HtmlReportGenerator:
    @classmethod
    def generate_html(cls, report, output_path):
        report_json_str = json.dumps(report)

        p = report.get("profile", {})
        c = report.get("contacts", {})
        act = report.get("activity", {})
        locs = [l for l in report.get("locations", []) if l.get("lat") and l.get("lng")]
        hts = report.get("hashtags", [])
        mts = report.get("mentions", [])
        m = report.get("media_stats", {})

        safe_bio = html.escape(p.get('biography') or '').replace('\n', '<br>')
        safe_full_name = html.escape(p.get('full_name') or '')
        safe_username = html.escape(p.get('username') or 'Unknown')

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>TIKDAM // RECON - @{safe_username}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700;800&display=swap" rel="stylesheet">
  <style>
    body {{
      background-color: #06080c;
      color: #cbd5e1;
      font-family: 'JetBrains Mono', monospace;
      letter-spacing: -0.02em;
    }}
    .hacker-border {{
      border: 1px solid rgba(255, 255, 255, 0.08);
      background: #0b0f17;
    }}
    .hacker-border:hover {{
      border-color: rgba(0, 255, 136, 0.25);
    }}
    .neon-text {{
      color: #00ff88;
      text-shadow: 0 0 12px rgba(0, 255, 136, 0.35);
    }}
    .cyan-text {{
      color: #00e5ff;
      text-shadow: 0 0 12px rgba(0, 229, 255, 0.35);
    }}
    #map {{
      height: 380px;
      border-radius: 0.5rem;
      filter: saturate(1.2) contrast(1.1);
    }}
    .leaflet-popup-content-wrapper {{
      background: #0b0f17 !important;
      color: #e2e8f0 !important;
      border: 1px solid #00ff88 !important;
      font-family: 'JetBrains Mono', monospace !important;
      font-size: 11px !important;
      border-radius: 4px !important;
    }}
    .leaflet-popup-tip {{
      background: #0b0f17 !important;
    }}
  </style>
</head>
<body class="p-4 md:p-8 max-w-7xl mx-auto space-y-6">

  <div class="hacker-border rounded-lg p-5 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-l-4 border-l-[#00ff88]">
    <div class="flex items-center gap-4">
      <div class="w-14 h-14 rounded border border-[#00ff88]/40 bg-black flex items-center justify-center font-bold text-xl text-[#00ff88] overflow-hidden">
        {'<img src="' + p.get('profile_pic_url', '') + '" class="w-full h-full object-cover">' if p.get('profile_pic_url') else safe_username[0].upper()}
      </div>
      <div>
        <div class="flex items-center gap-2">
          <span class="text-xs px-1.5 py-0.5 rounded bg-[#00ff88]/10 text-[#00ff88] border border-[#00ff88]/20 font-mono">TARGET</span>
          <h1 class="text-xl md:text-2xl font-bold text-white tracking-tight">@{safe_username}</h1>
          { '<span class="text-xs px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">VERIFIED</span>' if p.get('is_verified') else '' }
          { '<span class="text-xs px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-500/20">PRIVATE</span>' if p.get('is_private') else '<span class="text-xs px-2 py-0.5 rounded bg-[#00ff88]/10 text-[#00ff88] border border-[#00ff88]/20">PUBLIC</span>' }
        </div>
        <p class="text-gray-400 text-xs mt-1">{safe_full_name} <span class="text-gray-600">|</span> PK: <span class="text-gray-500 font-mono">{p.get('pk', 'N/A')}</span></p>
        <p class="text-gray-400 text-xs mt-2 max-w-2xl leading-relaxed font-mono">"{safe_bio or 'No bio available'}"</p>
      </div>
    </div>
    <div class="flex items-center gap-6 border-t md:border-t-0 md:border-l border-gray-800 pt-3 md:pt-0 md:pl-6 text-right">
      <div>
        <p class="text-xl font-bold neon-text">{p.get('follower_count', 0):,}</p>
        <p class="text-[10px] uppercase text-gray-500 tracking-wider">Followers</p>
      </div>
      <div>
        <p class="text-xl font-bold text-white">{p.get('following_count', 0):,}</p>
        <p class="text-[10px] uppercase text-gray-500 tracking-wider">Following</p>
      </div>
      <div>
        <p class="text-xl font-bold text-white">{p.get('media_count', 0):,}</p>
        <p class="text-[10px] uppercase text-gray-500 tracking-wider">Media</p>
      </div>
    </div>
  </div>

  <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
    
    <div class="hacker-border rounded-lg p-5 space-y-3">
      <div class="flex items-center justify-between border-b border-gray-800 pb-2">
        <h2 class="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-[#00ff88] animate-pulse"></span>
          Contact Discovery
        </h2>
        <span class="text-[10px] text-gray-500 font-mono">MODULE::INTEL</span>
      </div>
      <div class="space-y-2.5 text-xs">
        <div>
          <span class="text-gray-500 block text-[10px]">OFFICIAL BUSINESS EMAIL:</span>
          <span class="font-mono { 'neon-text font-bold' if c.get('public_email') else 'text-gray-600' }">{c.get('public_email') or 'NONE_DISCLOSED'}</span>
        </div>
        <div>
          <span class="text-gray-500 block text-[10px]">OFFICIAL BUSINESS PHONE:</span>
          <span class="font-mono { 'neon-text font-bold' if c.get('public_phone') else 'text-gray-600' }">{c.get('public_phone') or 'NONE_DISCLOSED'}</span>
        </div>
        { '<div><span class="text-gray-500 block text-[10px]">BIO DISCLOSED EMAIL:</span><span class="font-mono cyan-text font-semibold">' + ", ".join(c.get('bio_emails', [])) + '</span></div>' if c.get('bio_emails') else '' }
        { '<div><span class="text-gray-500 block text-[10px]">BIO DISCLOSED PHONE:</span><span class="font-mono cyan-text font-semibold">' + ", ".join(c.get('bio_phones', [])) + '</span></div>' if c.get('bio_phones') else '' }
        { '<div><span class="text-gray-500 block text-[10px]">WHATSAPP / TELEGRAM:</span><span class="font-mono text-gray-300">' + ", ".join(c.get('whatsapp', []) + c.get('telegram', [])) + '</span></div>' if (c.get('whatsapp') or c.get('telegram')) else '' }
        { '<div><span class="text-gray-500 block text-[10px]">EXTERNAL ASSETS:</span><ul class="mt-1 space-y-1">' + "".join([f'<li><a href="{l.get("url")}" target="_blank" class="text-cyan-400 hover:text-cyan-300 flex items-center gap-1">➔ {l.get("title")}</a></li>' for l in c.get('external_links', [])]) + '</ul></div>' if c.get('external_links') else '' }
      </div>
    </div>

    <div class="hacker-border rounded-lg p-5 space-y-3">
      <div class="flex items-center justify-between border-b border-gray-800 pb-2">
        <h2 class="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
          Activity Rhythms
        </h2>
        <span class="text-[10px] text-gray-500 font-mono">MODULE::CHRONO</span>
      </div>
      <div class="space-y-2.5 text-xs">
        <div>
          <span class="text-gray-500 block text-[10px]">TOTAL POSTS SAMPLED:</span>
          <span class="text-white font-mono font-bold">{act.get('total_posts_analyzed', 0)} records</span>
        </div>
        <div>
          <span class="text-gray-500 block text-[10px]">PEAK HOURS (UTC):</span>
          <span class="text-cyan-300 font-mono font-semibold">{", ".join(act.get('peak_hours_utc', [])) or 'N/A'}</span>
        </div>
        <div>
          <span class="text-gray-500 block text-[10px]">ACTIVE WEEKDAYS:</span>
          <span class="text-cyan-300 font-mono font-semibold">{", ".join(act.get('peak_weekdays', [])) or 'N/A'}</span>
        </div>
        <div>
          <span class="text-gray-500 block text-[10px]">DATE RANGE:</span>
          <span class="text-gray-400 font-mono text-[11px]">{act.get('first_post_date', 'N/A')[:10] if act.get('first_post_date') else ''} ➔ {act.get('latest_post_date', 'N/A')[:10] if act.get('latest_post_date') else ''}</span>
        </div>
      </div>
    </div>

    <div class="hacker-border rounded-lg p-5 space-y-3">
      <div class="flex items-center justify-between border-b border-gray-800 pb-2">
        <h2 class="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
          <span class="w-2 h-2 rounded-full bg-amber-400 animate-pulse"></span>
          Engagement Metrics
        </h2>
        <span class="text-[10px] text-gray-500 font-mono">MODULE::ANALYTICS</span>
      </div>
      <div class="space-y-2.5 text-xs">
        <div class="flex justify-between border-b border-gray-900 pb-1.5">
          <span class="text-gray-500">AVG LIKES / POST:</span>
          <span class="neon-text font-mono font-bold">{m.get('avg_likes_per_post', 0):,}</span>
        </div>
        <div class="flex justify-between border-b border-gray-900 pb-1.5">
          <span class="text-gray-500">AVG COMMENTS / POST:</span>
          <span class="text-white font-mono font-bold">{m.get('avg_comments_per_post', 0):,}</span>
        </div>
        <div class="flex justify-between border-b border-gray-900 pb-1.5">
          <span class="text-gray-500">TOTAL LIKES COUNTED:</span>
          <span class="text-gray-300 font-mono">{m.get('total_likes', 0):,}</span>
        </div>
        <div class="flex justify-between">
          <span class="text-gray-500">MEDIA SPLIT:</span>
          <span class="text-gray-400 font-mono">P:{m.get('format_breakdown', {}).get('Photo', 0)} | V:{m.get('format_breakdown', {}).get('Video / Reel', 0)} | C:{m.get('format_breakdown', {}).get('Carousel', 0)}</span>
        </div>
      </div>
    </div>

  </div>

  <div class="hacker-border rounded-lg p-5 space-y-3">
    <div class="flex items-center justify-between border-b border-gray-800 pb-2">
      <h2 class="text-xs font-bold uppercase tracking-wider text-white flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
        Geolocation Coordinates & Travel Path
      </h2>
      <span class="text-[10px] text-gray-500 font-mono">{len(locs)} COORDINATES</span>
    </div>
    <div id="map"></div>
  </div>

  <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
    <div class="hacker-border rounded-lg p-5 space-y-3">
      <div class="flex items-center justify-between border-b border-gray-800 pb-2">
        <h3 class="text-xs font-bold uppercase text-white">24h UTC Activity Histogram</h3>
        <span class="text-[10px] text-gray-500 font-mono">HOURLY</span>
      </div>
      <canvas id="hourlyChart" height="190"></canvas>
    </div>
    <div class="hacker-border rounded-lg p-5 space-y-3">
      <div class="flex items-center justify-between border-b border-gray-800 pb-2">
        <h3 class="text-xs font-bold uppercase text-white">Weekday Post Distribution</h3>
        <span class="text-[10px] text-gray-500 font-mono">WEEKDAY</span>
      </div>
      <canvas id="weekdayChart" height="190"></canvas>
    </div>
  </div>

  <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
    <div class="hacker-border rounded-lg p-5 space-y-3">
      <h3 class="text-xs font-bold uppercase text-white border-b border-gray-800 pb-2">Network Collaborators & Tagged Entities</h3>
      <div class="flex flex-wrap gap-1.5">
        {''.join([f'<span class="bg-gray-900 border border-cyan-500/30 text-cyan-400 font-mono text-[11px] px-2 py-0.5 rounded">@{u}<span class="text-gray-500">:{cnt}</span></span>' for u, cnt in mts]) if mts else '<span class="text-gray-600 text-xs">No mentions found.</span>'}
      </div>
    </div>
    <div class="hacker-border rounded-lg p-5 space-y-3">
      <h3 class="text-xs font-bold uppercase text-white border-b border-gray-800 pb-2">Top Disclosed Hashtags</h3>
      <div class="flex flex-wrap gap-1.5">
        {''.join([f'<span class="bg-gray-900 border border-[#00ff88]/30 text-[#00ff88] font-mono text-[11px] px-2 py-0.5 rounded">#{t}<span class="text-gray-500">:{cnt}</span></span>' for t, cnt in hts]) if hts else '<span class="text-gray-600 text-xs">No hashtags found.</span>'}
      </div>
    </div>
  </div>

  <script>
    const reportData = {report_json_str};

    const locations = {json.dumps(locs)};
    const map = L.map('map').setView([20, 0], 2);
    L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
      attribution: '&copy; CartoDB &copy; OpenStreetMap',
      subdomains: 'abcd',
      maxZoom: 19
    }}).addTo(map);

    if (locations.length > 0) {{
      const markers = [];
      locations.forEach(loc => {{
        if (loc.lat && loc.lng) {{
          const circle = L.circleMarker([loc.lat, loc.lng], {{
            radius: 6,
            fillColor: "#00ff88",
            color: "#000",
            weight: 1,
            opacity: 1,
            fillOpacity: 0.9
          }}).addTo(map).bindPopup(`
            <div style="font-family: 'JetBrains Mono', monospace;">
              <strong style="color: #00ff88;">${{loc.name}}</strong><br>
              <span style="color: #888;">${{loc.date || ''}}</span><br>
              <span style="color: #ccc;">${{loc.snippet || ''}}</span>
            </div>
          `);
          markers.push(circle);
        }}
      }});
      if (markers.length > 0) {{
        const group = new L.featureGroup(markers);
        map.fitBounds(group.getBounds().pad(0.2));
      }}
    }}

    const hourlyData = reportData.activity.hourly_distribution || {{}};
    const hourlyLabels = Array.from({{length: 24}}, (_, i) => `${{String(i).padStart(2, '0')}}h`);
    const hourlyValues = hourlyLabels.map((_, i) => hourlyData[i] || 0);

    new Chart(document.getElementById('hourlyChart'), {{
      type: 'bar',
      data: {{
        labels: hourlyLabels,
        datasets: [{{
          data: hourlyValues,
          backgroundColor: '#00ff88',
          borderRadius: 2
        }}]
      }},
      options: {{
        responsive: true,
        plugins: {{ legend: {{ display: false }} }},
        scales: {{
          x: {{ ticks: {{ color: '#64748b', font: {{ family: 'JetBrains Mono', size: 10 }} }}, grid: {{ color: 'rgba(255,255,255,0.03)' }} }},
          y: {{ ticks: {{ color: '#64748b', font: {{ family: 'JetBrains Mono', size: 10 }} }}, grid: {{ color: 'rgba(255,255,255,0.03)' }}, beginAtZero: true }}
        }}
      }}
    }});

    const weekdayData = reportData.activity.weekday_distribution || {{}};
    const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
    const fullDays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

    new Chart(document.getElementById('weekdayChart'), {{
      type: 'bar',
      data: {{
        labels: days,
        datasets: [{{
          data: fullDays.map(d => weekdayData[d] || 0),
          backgroundColor: '#00e5ff',
          borderRadius: 2
        }}]
      }},
      options: {{
        responsive: true,
        plugins: {{ legend: {{ display: false }} }},
        scales: {{
          x: {{ ticks: {{ color: '#64748b', font: {{ family: 'JetBrains Mono', size: 10 }} }}, grid: {{ color: 'rgba(255,255,255,0.03)' }} }},
          y: {{ ticks: {{ color: '#64748b', font: {{ family: 'JetBrains Mono', size: 10 }} }}, grid: {{ color: 'rgba(255,255,255,0.03)' }}, beginAtZero: true }}
        }}
      }}
    }});
  </script>
</body>
</html>"""

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
