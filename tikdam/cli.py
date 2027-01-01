import sys
import json
import argparse
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

try:
    from tikdam.analyzer import ProfileAnalyzer
    from tikdam.report_generator import TerminalReporter, HtmlReportGenerator
except ImportError:
    from analyzer import ProfileAnalyzer
    from report_generator import TerminalReporter, HtmlReportGenerator


IG_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "x-ig-app-id": "936619743392459",
    "x-asbd-id": "198387",
    "x-ig-www-claim": "0",
    "x-requested-with": "XMLHttpRequest",
    "Referer": "https://www.instagram.com/",
}


def get_default_sample_path():
    base_dir = Path(__file__).resolve().parent
    p1 = base_dir / "sample_data.json"
    if p1.exists():
        return p1
    p2 = base_dir / "tikdam" / "sample_data.json"
    if p2.exists():
        return p2
    return p1


def fetch_profile(username):
    url = "https://www.instagram.com/api/v1/users/web_profile_info/?username=" + urllib.parse.quote(username)
    req = urllib.request.Request(url, headers=IG_HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 404, 429):
            return None
        raise
    try:
        data = json.loads(body)
    except ValueError:
        return None
    inner = data.get("data") if isinstance(data, dict) else None
    if isinstance(inner, dict) and inner.get("user"):
        return data
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Tikdam - Instagram Profile Intelligence & Data Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  tikdam --username someuser
  tikdam --demo
  tikdam -i profile_dump.json --html report.html
  tikdam -i network_traffic.har --html dashboard.html --json output.json
        """,
    )

    parser.add_argument("-i", "--input", help="Path to input JSON file or .har capture")
    parser.add_argument("--username", help="Fetch and analyze a public Instagram profile by username")
    parser.add_argument("--demo", action="store_true", help="Run with the bundled sample profile")
    parser.add_argument("--html", help="Path to export interactive HTML report (default: report.html)", default="report.html")
    parser.add_argument("--json", dest="export_json", help="Path to export JSON intelligence metrics")
    parser.add_argument("--no-html", action="store_true", help="Skip generating the HTML report")

    args = parser.parse_args()

    if args.username:
        username = args.username.lstrip("@")
        print(f"[*] Fetching public profile: @{username} ...")
        try:
            raw_json = fetch_profile(username)
        except Exception as e:
            print(f"[!] Failed to fetch profile: {e}")
            sys.exit(1)
        if not raw_json:
            print("[!] Instagram returned no public profile data (not found, login wall, or blocked).")
            print("    Capture the profile in your browser as a HAR and run: tikdam -i capture.har")
            sys.exit(1)
        report = ProfileAnalyzer.analyze_payload(raw_json).to_dict()
    else:
        if args.demo:
            input_path = get_default_sample_path()
            if not input_path.exists():
                print(f"[!] Error: Built-in sample data file not found at {input_path}")
                sys.exit(1)
            print(f"[*] Running in DEMO mode with: {input_path.name}")
        elif args.input:
            input_path = Path(args.input)
            if not input_path.exists():
                print(f"[!] Error: Input file not found: {input_path}")
                sys.exit(1)
        else:
            input_path = get_default_sample_path()
            print("[*] No input specified. Running in DEMO mode (use -i <file> or --help).")

        print(f"[*] Ingesting: {input_path} ...")

        try:
            if str(input_path).lower().endswith(".har"):
                print("[*] Parsing HAR network capture for Instagram endpoints...")
                report_obj = ProfileAnalyzer.parse_har_file(str(input_path))
                if not report_obj:
                    print("[!] Could not locate Instagram profile/feed data inside the HAR file.")
                    sys.exit(1)
                report = report_obj.to_dict()
            else:
                with open(input_path, "r", encoding="utf-8") as f:
                    raw_json = json.load(f)
                report = ProfileAnalyzer.analyze_payload(raw_json).to_dict()
        except Exception as e:
            print(f"[!] Failed to parse input data: {e}")
            sys.exit(1)

    TerminalReporter.print_report(report)

    if not args.no_html:
        html_out = Path(args.html).resolve()
        HtmlReportGenerator.generate_html(report, str(html_out))
        print(f"[✓] Interactive HTML Report generated at: file://{html_out}")

    if args.export_json:
        json_out = Path(args.export_json).resolve()
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"[✓] Structured JSON Metrics exported to: {json_out}")


if __name__ == "__main__":
    main()
