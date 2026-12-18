"""Build the existing Shadowrocket subscription from fixed and official rules."""
import re
from pathlib import Path
from urllib.request import Request, urlopen

OUTPUT = Path("AppleAI.sgmodule")
APPLE_URL = "https://support.apple.com/en-us/101555"
OPENAI_URL = "https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps"
HOST = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")
POLICY = "{{{固定出口}}}"
HEADER = """#!name=Siri AI + OpenAI
#!desc=iCloud、Siri 与 ChatGPT 共用代理，可在编辑参数中更换节点
#!arguments=固定出口:PROXY
#!arguments-desc=固定出口：填写完整节点名或手动策略组名，保留空格和符号。默认 PROXY 跟随首页节点。

[Rule]"""

FIXED = """
# iCloud
DOMAIN-SUFFIX,icloud.com
DOMAIN-SUFFIX,icloud.com.cn
DOMAIN-SUFFIX,icloudcdn.com
DOMAIN-SUFFIX,icloud-content.com
DOMAIN,mask-api.fe2.apple-dns.net

# Siri 与 Apple 搜索
DOMAIN,guzzoni.apple.com
DOMAIN,guzzoni-apple-com.v.aaplimg.com
DOMAIN-SUFFIX,smoot.apple.com
DOMAIN,api-siri-prod.apple.com
DOMAIN-SUFFIX,siri.apple.com
DOMAIN,gspe1-ssl.ls.apple.com

# Apple Intelligence 与中继
DOMAIN,apple-relay.cloudflare.com
DOMAIN,apple-relay.fastly-edge.com
DOMAIN,apple-relay.apple.com
DOMAIN,cp4.cloudflare.com
DOMAIN,apple-relay.akamaized.net
DOMAIN,apple-relay.mask.apple-dns.net
DOMAIN,apple-carry-relay.cloudflare.com
DOMAIN,humb.apple.com

# OpenAI / ChatGPT
DOMAIN-SUFFIX,openai.com
DOMAIN-SUFFIX,chatgpt.com
DOMAIN-SUFFIX,oaistatic.com
DOMAIN-SUFFIX,oaiusercontent.com
DOMAIN-SUFFIX,oaistatsig.com
DOMAIN-SUFFIX,chat.com
DOMAIN,cdn.openaimerge.com

# 登录、验证和其他共享服务
DOMAIN,challenges.cloudflare.com
DOMAIN-SUFFIX,workos.com
DOMAIN-SUFFIX,workoscdn.com
DOMAIN,workos.imgix.net
DOMAIN,js.stripe.com
DOMAIN,rum.browser-intake-datadoghq.com
DOMAIN,o207216.ingest.sentry.io
DOMAIN,o33249.ingest.sentry.io
""".strip()


def fetch(url, marker):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=35) as response:
        page = response.read().decode()
    return extract(page, marker)


def extract(page, marker):
    groups = re.findall(r"<(table|ul)\b[^>]*>(.*?)</\1>", page, re.S | re.I)
    block = next((body for _, body in groups if marker in body), "")
    names = {word for word in re.sub("<[^>]+>", " ", block).lower().split()
             if HOST.fullmatch(word.removeprefix("*."))}
    if marker not in names or not 3 <= len(names) <= 150:
        raise ValueError(f"Unexpected domain list for {marker}")
    return names


def matches(name, roots):
    return any(name == root or name.endswith("." + root) for root in roots)


def generate(apple, openai):
    lines = [HEADER]
    exact, suffixes = set(), set()

    def add(kind, host):
        if kind not in ("DOMAIN", "DOMAIN-SUFFIX") or not HOST.fullmatch(host):
            raise ValueError(f"Invalid rule: {kind},{host}")
        (suffixes if kind == "DOMAIN-SUFFIX" else exact).add(host)
        lines.append(f"{kind},{host},{POLICY}")

    for line in FIXED.splitlines():
        if not line or line.startswith("#"):
            lines.append(line)
        else:
            add(*line.split(","))

    sources = [
        (apple, ("apple.com",)),
        (openai, ("openai.com", "chatgpt.com", "oaistatic.com", "oaiusercontent.com",
                  "oaistatsig.com", "openaimerge.com")),
    ]
    for source, roots in sources:
        # Process parents first. A new suffix must not silently widen a fixed exact rule.
        for entry in sorted(source, key=lambda s: (s.removeprefix("*.").count("."), s)):
            host = entry.removeprefix("*.")
            wildcard = entry != host
            if matches(host, suffixes) or (not wildcard and host in exact):
                continue
            if (not matches(host, roots) or host in roots
                    or (wildcard and any(matches(h, [host]) for h in exact | suffixes))):
                print("Review:", entry)
                continue
            add("DOMAIN-SUFFIX" if wildcard else "DOMAIN", host)

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    apple = fetch(APPLE_URL, "apple-relay.apple.com")
    openai = fetch(OPENAI_URL, "*.oaistatic.com")
    OUTPUT.write_text(generate(apple, openai), encoding="utf-8")
