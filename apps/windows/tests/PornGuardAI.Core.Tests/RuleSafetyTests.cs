using PornGuardAI.Core.Rules;
using Xunit;

namespace PornGuardAI.Core.Tests;

public sealed class WebsiteRuleEvaluatorTests
{
    [Fact]
    public void BlockRuleMatchesExactHostAndSubdomains()
    {
        var rules = new[]
        {
            new WebsiteRule("example.com", WebsiteRuleAction.Block)
        };

        Assert.Equal(WebsiteDecision.Blocked,
            WebsiteRuleEvaluator.Evaluate("https://example.com/path", rules).Decision);
        Assert.Equal(WebsiteDecision.Blocked,
            WebsiteRuleEvaluator.Evaluate("https://news.example.com", rules).Decision);
    }

    [Fact]
    public void HostLookalikeDoesNotMatch()
    {
        var rules = new[]
        {
            new WebsiteRule("example.com", WebsiteRuleAction.Block)
        };

        Assert.Equal(WebsiteDecision.NoMatch,
            WebsiteRuleEvaluator.Evaluate("https://example.com.attacker.test", rules).Decision);
        Assert.Equal(WebsiteDecision.NoMatch,
            WebsiteRuleEvaluator.Evaluate("https://notexample.com", rules).Decision);
    }

    [Fact]
    public void ExplicitAllowRuleOverridesMatchingBlockRule()
    {
        var rules = new[]
        {
            new WebsiteRule("example.com", WebsiteRuleAction.Block),
            new WebsiteRule("school.example.com", WebsiteRuleAction.Allow)
        };

        Assert.Equal(WebsiteDecision.Allowed,
            WebsiteRuleEvaluator.Evaluate("https://school.example.com/class", rules).Decision);
        Assert.Equal(WebsiteDecision.Blocked,
            WebsiteRuleEvaluator.Evaluate("https://news.example.com", rules).Decision);
    }

    [Fact]
    public void DisabledRulesAreIgnored()
    {
        var rules = new[]
        {
            new WebsiteRule("example.com", WebsiteRuleAction.Block, Enabled: false)
        };

        Assert.Equal(WebsiteDecision.NoMatch,
            WebsiteRuleEvaluator.Evaluate("https://example.com", rules).Decision);
    }

    [Theory]
    [InlineData("")]
    [InlineData("not a URL")]
    [InlineData("file:///C:/notes.txt")]
    [InlineData("ftp://example.com")]
    public void InvalidOrUnsupportedAddressesNeverMatch(string url)
    {
        var rules = new[]
        {
            new WebsiteRule("example.com", WebsiteRuleAction.Block)
        };

        Assert.Equal(WebsiteDecision.InvalidUrl,
            WebsiteRuleEvaluator.Evaluate(url, rules).Decision);
    }

    [Fact]
    public void UrlWithUnicodeHostnameIsNormalized()
    {
        Assert.True(WebsiteRuleEvaluator.TryNormalizeHost("https://bücher.example/path", out var host));
        Assert.Equal("xn--bcher-kva.example", host);
    }
}

public sealed class KeywordRuleEvaluatorTests
{
    [Fact]
    public void ExactPhraseIsTheDefaultAndDoesNotMatchSubstrings()
    {
        Assert.True(KeywordRuleEvaluator.Matches("Read the EXAM tips today", "exam tips"));
        Assert.False(KeywordRuleEvaluator.Matches("examination tips", "exam tips"));
        Assert.False(KeywordRuleEvaluator.Matches("exam tipster", "exam tips"));
    }

    [Fact]
    public void AnyWordMatchingRequiresExplicitOptIn()
    {
        Assert.False(KeywordRuleEvaluator.Matches("exam timetable", "exam tips"));
        Assert.True(KeywordRuleEvaluator.Matches(
            "exam timetable",
            "exam tips",
            KeywordMatchMode.AnyWord));
    }

    [Fact]
    public void OnlySelectedScopesAreEvaluated()
    {
        var rule = new KeywordRule(
            "exam tips",
            [KeywordScope.PageTitle],
            KeywordMatchMode.ExactPhrase);

        Assert.Empty(KeywordRuleEvaluator.Evaluate(
            [rule],
            url: "https://example.test/exam-tips",
            pageTitle: "School timetable",
            visibleText: "Exam tips are shown here."));

        Assert.Single(KeywordRuleEvaluator.Evaluate(
            [rule],
            pageTitle: "Exam tips for the final"));
    }

    [Fact]
    public void VisibleTextIsNotCheckedUnlessTheRuleSelectsThatScope()
    {
        var titleOnly = new KeywordRule("study guide", [KeywordScope.PageTitle]);

        Assert.Empty(KeywordRuleEvaluator.Evaluate(
            [titleOnly],
            pageTitle: "Science notes",
            visibleText: "Study guide"));

        var visibleTextRule = titleOnly with { Scopes = [KeywordScope.VisibleText] };
        Assert.Single(KeywordRuleEvaluator.Evaluate(
            [visibleTextRule],
            visibleText: "Study guide"));
    }

    [Fact]
    public void NoLeetspeakOrFuzzySubstitutionIsApplied()
    {
        Assert.False(KeywordRuleEvaluator.Matches("cl4ss schedule", "class schedule"));
    }

    [Fact]
    public void DisabledKeywordRulesAreIgnored()
    {
        var rule = new KeywordRule("exam tips", [KeywordScope.PageTitle], Enabled: false);
        Assert.Empty(KeywordRuleEvaluator.Evaluate([rule], pageTitle: "Exam tips"));
    }
}

public sealed class MediaModerationPolicyTests
{
    [Theory]
    [InlineData(MediaSignal.ClearExplicit)]
    [InlineData(MediaSignal.Suggestive)]
    [InlineData(MediaSignal.Uncertain)]
    [InlineData(MediaSignal.Unavailable)]
    public void MediaSignalsNeverBlockTheWholePage(MediaSignal signal)
    {
        var result = MediaModerationPolicy.Evaluate(signal, blurSuggestive: true);

        Assert.False(result.BlocksWholePage);
    }

    [Fact]
    public void ClearExplicitSignalAffectsOnlyTheSelectedItem()
    {
        var result = MediaModerationPolicy.Evaluate(MediaSignal.ClearExplicit);

        Assert.Equal(MediaTreatment.BlurThisItem, result.Treatment);
        Assert.False(result.BlocksWholePage);
    }

    [Fact]
    public void SuggestiveSignalDoesNotBlurByDefault()
    {
        var result = MediaModerationPolicy.Evaluate(MediaSignal.Suggestive);

        Assert.Equal(MediaTreatment.NoChange, result.Treatment);
        Assert.False(result.BlocksWholePage);
    }

    [Fact]
    public void UncertainAndUnavailableAreNotReportedAsSafe()
    {
        var uncertain = MediaModerationPolicy.Evaluate(MediaSignal.Uncertain);
        var unavailable = MediaModerationPolicy.Evaluate(MediaSignal.Unavailable);

        Assert.Equal(MediaTreatment.NotEvaluated, uncertain.Treatment);
        Assert.Contains("Uncertain", uncertain.StatusMessage);
        Assert.Equal(MediaTreatment.NotEvaluated, unavailable.Treatment);
        Assert.Contains("unavailable", unavailable.StatusMessage);
    }
}
