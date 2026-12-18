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
        self.assertTrue(self.module.startswith(build.generate(set(), set())))
        self.assertIn("#!arguments=固定出口:PROXY\n", self.module)
        self.assertEqual(self.module.count("[Rule]"), 1)
        for kind, name, policy in self.rules:
            self.assertIn(kind, ("DOMAIN", "DOMAIN-SUFFIX"))
            self.assertEqual(policy, "{{{固定出口}}}")
            self.assertRegex(name, r"^(?:[a-z0-9-]+\.)+[a-z]{2,}$")
            self.assertEqual(1, sum(name == root or
                                    (k == "DOMAIN-SUFFIX" and name.endswith("." + root))
                                    for k, root, _ in self.rules), name)

    def test_original_and_extended_routes(self):
        # Includes the original 24 routes, iCloud, and redundant child names.
        hosts = """
            guzzoni.apple.com apple-relay.apple.com apple-relay.cloudflare.com
            apple-relay.fastly-edge.com cp4.cloudflare.com mask-api.icloud.com
            mask-api.fe2.apple-dns.net apple-relay.akamaized.net
            apple-relay.mask.apple-dns.net apple-carry-relay.cloudflare.com
            api-siri-prod.apple.com seed.siri.apple.com gspe1-ssl.ls.apple.com
            gateway.icloud.com probe.icloud.com metrics.icloud.com
            guzzoni-apple-com.v.aaplimg.com humb.apple.com api.openai.com
            platform.openai.com cdn.platform.openai.com auth0.openai.com
            setup.auth.openai.com ws.chatgpt.com cdn.openaimerge.com
            challenges.cloudflare.com workos.imgix.net js.stripe.com
            rum.browser-intake-datadoghq.com o207216.ingest.sentry.io o33249.ingest.sentry.io
        """.split()
        suffixes = """
            smoot.apple.com ubiq.icloud.com openai.com chatgpt.com oaistatic.com
            oaiusercontent.com oaistatsig.com chat.com icloud.com icloud.com.cn
            icloudcdn.com icloud-content.com siri.apple.com auth.openai.com
            workos.com workoscdn.com
        """.split()
        for name in suffixes:
            hosts.extend([name, "a.b." + name])
        for choice in ("PROXY", "AI", "🇺🇸 测试节点 01-[中继]"):
            rules = parse(self.module.replace("{{{固定出口}}}", choice))
            for name in hosts:
                self.assertEqual(lookup(rules, name), choice, name)

    def test_unrelated_domains(self):
        for name in ("notopenai.com", "icloud.com.cn.example.org", "www.12306.cn",
                     "www.apple.com", "other.apple-dns.net", "www.cloudflare.com"):
            self.assertIsNone(lookup(self.rules, name), name)

    def test_official_updates(self):
        module = build.generate(
            {"*.apple.com", "*.guzzoni.apple.com", "*.new.apple.com", "x.new.apple.com"},
            {"api.openai.com", "other.example.org", "new.openaimerge.com"})
        rules = parse(module)
        self.assertEqual(lookup(rules, "x.new.apple.com"), build.POLICY)
        self.assertEqual(lookup(rules, "new.openaimerge.com"), build.POLICY)
        self.assertEqual(len(rules), len(parse(build.generate(set(), set()))) + 2)
        for name in ("other.example.org", "test.guzzoni.apple.com", "www.apple.com"):
            self.assertIsNone(lookup(rules, name))

    def test_source_format(self):
        page = "<ul><li>*.openai.com</li><li>*.oaistatic.com</li><li>chatgpt.com</li></ul>"
        self.assertEqual(build.extract(page, "*.oaistatic.com"),
                         {"*.openai.com", "*.oaistatic.com", "chatgpt.com"})
        for broken in ("", "<ul>*.oaistatic.com</ul>", page.replace("*.oaistatic.com", "foo.com")):
            with self.assertRaises(ValueError):
                build.extract(broken, "*.oaistatic.com")
