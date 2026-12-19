"""Build the existing Shadowrocket subscription from fixed and official rules."""
import re
from pathlib import Path
from urllib.request import Request, urlopen

OUTPUT = Path("AppleAI.sgmodule")
DIRECT_OUTPUT = Path("AppleAI-Update-Direct.sgmodule")
DIRECT_UPDATE_HOSTS = ("updates.cdn-apple.com", "updates-http.cdn-apple.com")
APPLE_URL = "https://support.apple.com/en-us/101555"
OPENAI_URL = "https://help.openai.com/en/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps"
HOST = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")
AI_POLICY = "{{{固定出口}}}"
APPLE_POLICY = "{{{Apple出口}}}"
HEADER = r"""#!name=Siri AI + OpenAI
#!desc=Siri AI、ChatGPT 和普通 Apple 服务可在编辑参数中分别选择出口
#!arguments=固定出口:PROXY,Apple出口:PROXY
#!arguments-desc=固定出口：Siri、Apple 智能、ChatGPT 和 6 条 iCloud 例外。\nApple出口：其余 iCloud、App Store、Apple Music 和系统更新。\n两项均可填写完整节点名或策略组名，默认 PROXY 跟随首页节点。

[Rule]"""

AI_RULES = """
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

# 原版 iCloud 例外，优先于通用 iCloud 和 Apple DNS 规则
DOMAIN,mask-api.icloud.com
DOMAIN,mask-api.fe2.apple-dns.net
DOMAIN,gateway.icloud.com
DOMAIN,probe.icloud.com
DOMAIN,metrics.icloud.com
DOMAIN-SUFFIX,ubiq.icloud.com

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


APPLE_RULES = """
DOMAIN-SUFFIX,apple.com
DOMAIN-SUFFIX,apple.com.cn
DOMAIN-SUFFIX,apple.cn
DOMAIN-SUFFIX,apple-dns.net
DOMAIN-SUFFIX,aaplimg.com
DOMAIN-SUFFIX,icloud.com
DOMAIN-SUFFIX,icloud.com.cn
DOMAIN-SUFFIX,icloudcdn.com
DOMAIN-SUFFIX,icloud-content.com
DOMAIN-SUFFIX,apple-cloudkit.com
DOMAIN-SUFFIX,apple-livephotoskit.com
DOMAIN-SUFFIX,apple-mapkit.com
DOMAIN,token.safebrowsing.apple
DOMAIN,app-site-association.networking.apple
DOMAIN-SUFFIX,apzones.com
DOMAIN-SUFFIX,me.com
DOMAIN-SUFFIX,mac.com
DOMAIN-SUFFIX,mzstatic.com
DOMAIN-SUFFIX,itunes.com
DOMAIN-SUFFIX,appstore.com
DOMAIN-SUFFIX,applemusic.com
DOMAIN-SUFFIX,cdn-apple.com
DOMAIN,appldnld.apple.com.edgesuite.net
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

    def add(kind, host, policy=AI_POLICY):
        if kind not in ("DOMAIN", "DOMAIN-SUFFIX") or not HOST.fullmatch(host):
            raise ValueError(f"Invalid rule: {kind},{host}")
        (suffixes if kind == "DOMAIN-SUFFIX" else exact).add(host)
        lines.append(f"{kind},{host},{policy}")

    for line in AI_RULES.splitlines():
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

    # First match wins. Generated Siri/AI exceptions must also precede apple.com.
    lines.extend(["", "# iCloud、App Store、Apple Music 和系统更新"])
    for line in APPLE_RULES.splitlines():
        add(*line.split(","), policy=APPLE_POLICY)

    return "\n".join(lines) + "\n"


def update_direct_variant(base):
    """Keep both standard parameters; change only exact software-download hosts."""
    base = re.sub(r"^#!name=.*$", "#!name=Siri AI · 更新下载直连", base, count=1, flags=re.M)
    base = re.sub(r"^#!desc=.*$", "#!desc=保留 Siri 与 iCloud 的原有出口，仅让两个系统更新下载域名直连",
                  base, count=1, flags=re.M)
    anchor = "[Rule]\n"
    if base.count(anchor) != 1:
        raise ValueError("Unexpected module structure")
    exceptions = "".join(f"DOMAIN,{host},DIRECT\n" for host in DIRECT_UPDATE_HOSTS)
    return base.replace(anchor, anchor + "\n# Apple 系统更新下载（精确匹配）\n" + exceptions, 1)


if __name__ == "__main__":
    apple = fetch(APPLE_URL, "apple-relay.apple.com")
    openai = fetch(OPENAI_URL, "*.oaistatic.com")
    base = generate(apple, openai)
    variant = update_direct_variant(base)
    OUTPUT.write_text(base, encoding="utf-8")
    DIRECT_OUTPUT.write_text(variant, encoding="utf-8")
