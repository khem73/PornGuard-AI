namespace PornGuardAI.Core.Rules;

public enum WebsiteRuleAction
{
    Block,
    Allow
}

public sealed record WebsiteRule(
    string Host,
    WebsiteRuleAction Action,
    bool Enabled = true,
    bool IncludeSubdomains = true);

public enum WebsiteDecision
{
    NoMatch,
    Allowed,
    Blocked,
    InvalidUrl
}

public sealed record WebsiteRuleResult(
    WebsiteDecision Decision,
    string? MatchedHost = null,
    string Reason = "");

public enum KeywordScope
{
    Url,
    PageTitle,
    VisibleText
}

public enum KeywordMatchMode
{
    ExactPhrase,
    AnyWord
}

public sealed record KeywordRule(
    string Phrase,
    IReadOnlyList<KeywordScope> Scopes,
    KeywordMatchMode MatchMode = KeywordMatchMode.ExactPhrase,
    bool Enabled = true);

public sealed record KeywordRuleMatch(
    KeywordRule Rule,
    KeywordScope Scope);

public enum MediaSignal
{
    ClearExplicit,
    Suggestive,
    Uncertain,
    Unavailable
}

public enum MediaTreatment
{
    BlurThisItem,
    NoChange,
    NotEvaluated
}

public sealed record MediaPolicyResult(
    MediaSignal Signal,
    MediaTreatment Treatment,
    bool BlocksWholePage,
    string StatusMessage);
