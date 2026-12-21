"""Live read-only structural scan of Bittensor subnets.

Reads the free public Taoswap API, which needs no key and no account, and
summarizes subnet structure: how many subnets were read, how many sit on
thin alpha liquidity, and the largest pools. This is a dated observation
from a third-party indexer, not chain truth and not a rating. Every figure
can be re-read by running the command again.
"""
import json
import urllib.request

API_URL = "https://api.taoswap.org/v2/subnets/"
THIN_LIQUIDITY_TAO = 1000.0


def fetch(url: str = API_URL, timeout: float = 20.0) -> dict:
    request = urllib.request.Request(
        url, headers={"User-Agent": "tauway-scan/0.2"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def summarize(payload: dict, source: str = API_URL) -> dict:
    rows = [r for r in payload.get("results", []) if r.get("id")]
    def pool_tao(row):
        return float(row.get("root_in_pool") or row.get("tao_in") or 0)
    thin = [r for r in rows if pool_tao(r) < THIN_LIQUIDITY_TAO]
    largest = sorted(rows, key=pool_tao, reverse=True)[:5]
    return {
        "source": source,
        "subnets_read": len(rows),
        "thin_liquidity": len(thin),
        "thin_threshold_tao": THIN_LIQUIDITY_TAO,
        "largest": [
            {"netuid": r["id"], "name": r.get("name") or r.get("symbol"),
             "tao_in": round(pool_tao(r), 2),
             "active_miners": r.get("active_miners"),
             "emission_percent": r.get("emission_percent")}
            for r in largest],
        "caveat": ("Third-party indexer read, not a chain read. Liquidity "
                   "is a structure observation, not a quality rating. "
                   "Re-run the command to re-read every figure."),
    }


def render(summary: dict) -> str:
    lines = [
        f"source: {summary['source']}",
        f"subnets read: {summary['subnets_read']}",
        f"thin liquidity (under {summary['thin_threshold_tao']:.0f} TAO in pool): "
        f"{summary['thin_liquidity']}",
        "largest pools:",
    ]
    for row in summary["largest"]:
        lines.append(f"  netuid {row['netuid']} {row['name']}: "
                     f"{row['tao_in']} TAO in pool, "
                     f"active miners {row['active_miners']}, "
                     f"emission {row['emission_percent']} percent")
    lines.append(f"caveat: {summary['caveat']}")
    return "\n".join(lines)
