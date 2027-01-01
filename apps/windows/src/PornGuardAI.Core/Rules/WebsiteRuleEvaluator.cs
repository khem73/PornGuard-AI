using System.Globalization;
using System.Net;

namespace PornGuardAI.Core.Rules;

/// <summary>
/// Evaluates only host-based rules explicitly configured by the user.
/// No substring matching and no implicit domain list is applied here.
/// </summary>
public static class WebsiteRuleEvaluator
{
    public static WebsiteRuleResult Evaluate(
        string? url,
        IEnumerable<WebsiteRule>? rules)
    {
        if (!TryGetHost(url, out var requestHost))
        {
            return new WebsiteRuleResult(
                WebsiteDecision.InvalidUrl,
                Reason: "Only valid HTTP and HTTPS addresses can be checked.");
        }

        var matchingRules = (rules ?? [])
            .Where(rule => rule is not null && rule.Enabled)
            .Select(rule => new
            {
                Rule = rule,
                Host = TryNormalizeHost(rule.Host, out var normalized) ? normalized : null
            })
            .Where(x => x.Host is not null &&
                        HostMatches(requestHost, x.Host, x.Rule.IncludeSubdomains))
            .ToArray();

        // An explicit allow entry is an intentional user exception. It wins
        // over a broad block entry so users can keep a specific site accessible.
        var allow = matchingRules.FirstOrDefault(x => x.Rule.Action == WebsiteRuleAction.Allow);
        if (allow is not null)
        {
            return new WebsiteRuleResult(
                WebsiteDecision.Allowed,
                allow.Host,
                "An enabled allow rule matched this address.");
        }

        var block = matchingRules.FirstOrDefault(x => x.Rule.Action == WebsiteRuleAction.Block);
        if (block is not null)
        {
            return new WebsiteRuleResult(
                WebsiteDecision.Blocked,
                block.Host,
                "An enabled block rule matched this address.");
        }

        return new WebsiteRuleResult(
            WebsiteDecision.NoMatch,
            Reason: "No enabled user website rule matched this address.");
    }

    public static bool TryNormalizeHost(string? input, out string host)
    {
        host = string.Empty;
        if (string.IsNullOrWhiteSpace(input))
        {
            return false;
        }

        var candidate = input.Trim();
        if (!candidate.Contains("://", StringComparison.Ordinal))
        {
            candidate = "https://" + candidate;
        }

        if (!Uri.TryCreate(candidate, UriKind.Absolute, out var uri) ||
            (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps) ||
            !string.IsNullOrEmpty(uri.UserInfo))
        {
            return false;
        }

        var rawHost = uri.IdnHost.TrimEnd('.').ToLowerInvariant();
        if (rawHost.Length is 0 or > 253)
        {
            return false;
        }

        if (IPAddress.TryParse(rawHost, out _))
        {
            host = rawHost;
            return true;
        }

        try
        {
            host = new IdnMapping().GetAscii(rawHost).ToLowerInvariant();
        }
        catch (ArgumentException)
        {
            host = string.Empty;
            return false;
        }

        var labels = host.Split('.');
        if (labels.Length < 2 ||
            labels.Any(label =>
                label.Length is 0 or > 63 ||
                label.StartsWith("-", StringComparison.Ordinal) ||
                label.EndsWith("-", StringComparison.Ordinal) ||
                label.Any(ch => !char.IsAsciiLetterOrDigit(ch) && ch != '-')))
        {
            host = string.Empty;
            return false;
        }

        return true;
    }

    private static bool TryGetHost(string? url, out string host)
    {
        host = string.Empty;
        if (string.IsNullOrWhiteSpace(url) ||
            !Uri.TryCreate(url.Trim(), UriKind.Absolute, out var uri) ||
            (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps))
        {
            return false;
        }

        return TryNormalizeHost(uri.Host, out host);
    }

    private static bool HostMatches(string requestHost, string ruleHost, bool includeSubdomains)
    {
        if (string.Equals(requestHost, ruleHost, StringComparison.OrdinalIgnoreCase))
        {
            return true;
        }

        return includeSubdomains &&
               requestHost.EndsWith("." + ruleHost, StringComparison.OrdinalIgnoreCase);
    }
}
