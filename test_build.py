import unittest

import build


def parse(module):
    return [line.split(",") for line in module.split("[Rule]\n")[1].splitlines()
            if line and not line.startswith("#")]


def lookup(rules, host):
    return next((policy for kind, domain, policy in rules
                 if host == domain or (kind == "DOMAIN-SUFFIX" and host.endswith("." + domain))),
                None)


class SubscriptionTests(unittest.TestCase):
    def setUp(self):
        self.module = build.OUTPUT.read_text(encoding="utf-8")
        self.rules = parse(self.module)

    def test_subscription(self):
        self.assertIn("#!arguments=固定出口:PROXY,Apple出口:PROXY\n", self.module)
        self.assertEqual(self.module.count("[Rule]"), 1)
        self.assertEqual(build.AI_POLICY, "{{{固定出口}}}")
        self.assertEqual(build.APPLE_POLICY, "{{{Apple出口}}}")
        fixed = parse(build.generate(set(), set()))
        for rule in fixed:
            self.assertIn(rule, self.rules)
        for kind, name, policy in self.rules:
            self.assertIn(kind, ("DOMAIN", "DOMAIN-SUFFIX"))
            self.assertIn(policy, (build.AI_POLICY, build.APPLE_POLICY))
            self.assertRegex(name, r"^(?:[a-z0-9-]+\.)+[a-z]{2,}$")
            self.assertEqual(lookup(self.rules, name), policy, name)
            # Different policies may overlap: an AI host takes priority over apple.com.
            self.assertEqual(1, sum(name == root or
                                    (k == "DOMAIN-SUFFIX" and name.endswith("." + root))
                                    for k, root, p in self.rules if p == policy), name)

    def test_ai_routes(self):
        hosts = """
            guzzoni.apple.com apple-relay.apple.com apple-relay.cloudflare.com
            apple-relay.fastly-edge.com cp4.cloudflare.com apple-relay.akamaized.net
            apple-relay.mask.apple-dns.net apple-carry-relay.cloudflare.com
            api-siri-prod.apple.com seed.siri.apple.com gspe1-ssl.ls.apple.com
            guzzoni-apple-com.v.aaplimg.com humb.apple.com api.openai.com
            platform.openai.com cdn.platform.openai.com auth0.openai.com
            setup.auth.openai.com ws.chatgpt.com cdn.openaimerge.com
            challenges.cloudflare.com workos.imgix.net js.stripe.com
            rum.browser-intake-datadoghq.com o207216.ingest.sentry.io o33249.ingest.sentry.io
        """.split()
        suffixes = """
            smoot.apple.com openai.com chatgpt.com oaistatic.com oaiusercontent.com
            oaistatsig.com chat.com siri.apple.com auth.openai.com workos.com workoscdn.com
        """.split()
        for name in suffixes:
            hosts.extend([name, "a.b." + name])
        for name in hosts:
            self.assertEqual(lookup(self.rules, name), build.AI_POLICY, name)

    def test_apple_routes(self):
        hosts = """
            p107-caldav.icloud.com www.icloud.com.cn icloud.com mask.icloud.com
            ping.ubiq-test.icloud.com sub.gateway.icloud.com sub.mask-api.fe2.apple-dns.net
            cdn.icloudcdn.com photos.icloud-content.com api.apple-cloudkit.com
            apps.apple.com music.apple.com uts-api.itunes.apple.com is1.mzstatic.com
            mesu.apple.com updates.cdn-apple.com appldnld.apple.com.edgesuite.net
            www.apple.com.cn apple.cn www.apple.com other.apple-dns.net
        """.split()
        for name in hosts:
            self.assertEqual(lookup(self.rules, name), build.APPLE_POLICY, name)

    def test_mapkit_safari_and_universal_links(self):
        for name in ("apple-mapkit.com", "example.apple-mapkit.com",
                     "token.safebrowsing.apple", "app-site-association.networking.apple"):
            self.assertEqual(lookup(self.rules, name), build.APPLE_POLICY, name)
        for name in ("notapple-mapkit.com", "apple-mapkit.com.example.org",
                     "other.safebrowsing.apple", "other.networking.apple"):
            self.assertIsNone(lookup(self.rules, name), name)

    def test_icloud_exceptions_with_apple_direct(self):
        rules = parse(self.module.replace(build.AI_POLICY, "AI").replace(build.APPLE_POLICY, "DIRECT"))
        for name in ("mask-api.icloud.com", "mask-api.fe2.apple-dns.net", "gateway.icloud.com",
                     "probe.icloud.com", "metrics.icloud.com", "ubiq.icloud.com", "sync.ubiq.icloud.com"):
            self.assertEqual(lookup(rules, name), "AI", name)
        for name in ("p107-caldav.icloud.com", "uts-api.itunes.apple.com", "apps.apple.com",
                     "updates.cdn-apple.com", "notubiq.icloud.com", "sub.metrics.icloud.com"):
            self.assertEqual(lookup(rules, name), "DIRECT", name)

    def test_independent_choices(self):
        for ai, apple in [("PROXY", "PROXY"), ("AI", "Apple"), ("AI", "DIRECT"),
                          ("🇺🇸 测试节点 01-[中继]", "PROXY"), ("PROXY", "测试节点 02"), ("测试节点 01", "测试节点 02")]:
            rules = parse(self.module.replace(build.AI_POLICY, ai).replace(build.APPLE_POLICY, apple))
            for name in ("apple-relay.apple.com", "guzzoni.apple.com", "chatgpt.com",
                         "gateway.icloud.com", "sync.ubiq.icloud.com"):
                self.assertEqual(lookup(rules, name), ai)
            for name in ("p107-caldav.icloud.com", "music.apple.com", "apps.apple.com",
                         "token.safebrowsing.apple", "app-site-association.networking.apple",
                         "example.apple-mapkit.com"):
                self.assertEqual(lookup(rules, name), apple)

    def test_unrelated_domains(self):
        for name in ("notopenai.com", "icloud.com.cn.example.org", "www.12306.cn",
                     "notapple.com", "other.edgesuite.net", "www.cloudflare.com"):
            self.assertIsNone(lookup(self.rules, name), name)

    def test_official_updates(self):
        module = build.generate(
            {"*.apple.com", "*.guzzoni.apple.com", "*.new.apple.com", "x.new.apple.com"},
            {"api.openai.com", "other.example.org", "new.openaimerge.com"})
        rules = parse(module)
        self.assertEqual(lookup(rules, "x.new.apple.com"), build.AI_POLICY)
        self.assertEqual(lookup(rules, "new.openaimerge.com"), build.AI_POLICY)
        self.assertEqual(len(rules), len(parse(build.generate(set(), set()))) + 2)
        self.assertIsNone(lookup(rules, "other.example.org"))
        for name in ("test.guzzoni.apple.com", "www.apple.com"):
            self.assertEqual(lookup(rules, name), build.APPLE_POLICY)

    def test_update_direct_variant_is_generated_and_isolated(self):
        variant = build.DIRECT_OUTPUT.read_text(encoding="utf-8")
        self.assertEqual(variant, build.update_direct_variant(self.module))
        self.assertIn("#!arguments=固定出口:PROXY,Apple出口:PROXY\n", variant)
        candidate = parse(variant)
        self.assertEqual(candidate[:2], [["DOMAIN", h, "DIRECT"] for h in build.DIRECT_UPDATE_HOSTS])
        self.assertEqual(candidate[2:], self.rules)
        hosts = {host for _, host, _ in self.rules} | {"example." + host for _, host, _ in self.rules}
        hosts |= {"updates.cdn-apple.com.example.org", "evilupdates.cdn-apple.com",
                  "updates.cdn-apple.com", "updates-http.cdn-apple.com"}
        for host in hosts:
            expected = "DIRECT" if host in build.DIRECT_UPDATE_HOSTS else lookup(self.rules, host)
            self.assertEqual(lookup(candidate, host), expected, host)

    def test_source_format(self):
        page = "<ul><li>*.openai.com</li><li>*.oaistatic.com</li><li>chatgpt.com</li></ul>"
        self.assertEqual(build.extract(page, "*.oaistatic.com"),
                         {"*.openai.com", "*.oaistatic.com", "chatgpt.com"})
        for broken in ("", "<ul>*.oaistatic.com</ul>", page.replace("*.oaistatic.com", "foo.com")):
            with self.assertRaises(ValueError):
                build.extract(broken, "*.oaistatic.com")
