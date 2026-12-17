"""Q2: fetch student scores from an API, compute the average, draw a bar chart."""
import argparse
import functools
import http.server
import sys
import threading
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to a file; no display needed
import matplotlib.pyplot as plt
import requests

DEFAULT_URL = "https://6b2392b23f297a0c91524d74.mockapi.io/api/v1/scores"  # hosted on mockapi.io
DATA_DIR = Path(__file__).parent / "data"


def start_local_api():
    """Serve data/scores.json on a free local port: the offline fallback."""
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # keep the output clean
            pass

    handler = functools.partial(QuietHandler, directory=DATA_DIR)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/scores.json"


def get_json(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def fetch_scores(url):
    try:
        data = get_json(url)
    except (requests.RequestException, ValueError) as e:
        if url != DEFAULT_URL:
            sys.exit(f"Could not load scores from {url}: {e}")
        print(f"mockapi.io unreachable ({e.__class__.__name__}), using the local copy instead")
        data = get_json(start_local_api())

    scores, skipped = [], []
    for row in data:
        name, score = row.get("name"), row.get("score")
        # Drop rows that would corrupt the average: no name, non-numeric, or out of range.
        if not name or not isinstance(score, (int, float)) or not 0 <= score <= 100:
            skipped.append(f"{name or '?'} (score {score!r})")
            continue
        scores.append((name, score))
    if skipped:
        shown = ", ".join(skipped[:5]) + (f" and {len(skipped) - 5} more" if len(skipped) > 5 else "")
        print(f"skipped {len(skipped)} invalid row(s): {shown}")
    return scores


def plot(scores, avg, out):
    names = [n for n, _ in scores]
    values = [s for _, s in scores]
    colors = ["tab:blue" if v >= avg else "tab:orange" for v in values]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(names, values, color=colors)
    ax.axhline(avg, color="red", linestyle="--", label=f"Average {avg:.1f}")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score")
    ax.set_title("Student test scores")
    ax.legend()
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(out, dpi=120)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=DEFAULT_URL, help="scores API (default: the mockapi.io endpoint)")
    parser.add_argument("--out", default="scores_chart.png")
    args = parser.parse_args()

    print(f"fetching scores from {args.url}")
    scores = fetch_scores(args.url)
    if not scores:
        sys.exit("No valid scores to average.")

    avg = sum(s for _, s in scores) / len(scores)
    print(f"{len(scores)} students, average score {avg:.2f}")
    print(f"highest: {max(scores, key=lambda x: x[1])}, lowest: {min(scores, key=lambda x: x[1])}")
    plot(scores, avg, args.out)
    print(f"chart saved to {args.out}")


if __name__ == "__main__":
    main()
