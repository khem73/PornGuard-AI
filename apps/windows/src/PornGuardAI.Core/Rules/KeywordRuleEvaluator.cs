using System.Globalization;
using System.Text;

namespace PornGuardAI.Core.Rules;

/// <summary>
/// Evaluates only user-authored keyword rules and only in scopes selected
/// on each rule. No built-in word list and no fuzzy/leet substitutions.
/// </summary>
public static class KeywordRuleEvaluator
{
    public static IReadOnlyList<KeywordRuleMatch> Evaluate(
        IEnumerable<KeywordRule>? rules,
        string? url = null,
        string? pageTitle = null,
        string? visibleText = null)
    {
        var matches = new List<KeywordRuleMatch>();

        foreach (var rule in rules ?? [])
        {
            if (rule is null || !rule.Enabled || string.IsNullOrWhiteSpace(rule.Phrase))
            {
                continue;
            }

            foreach (var scope in (rule.Scopes ?? Array.Empty<KeywordScope>()).Distinct())
            {
                var value = scope switch
                {
                    KeywordScope.Url => DecodeUrl(url),
                    KeywordScope.PageTitle => pageTitle,
                    KeywordScope.VisibleText => visibleText,
                    _ => null
                };

                if (string.IsNullOrWhiteSpace(value))
                {
                    continue;
                }

                if (Matches(value, rule.Phrase, rule.MatchMode))
                {
                    matches.Add(new KeywordRuleMatch(rule, scope));
                    break;
                }
            }
        }

        return matches;
    }

    public static bool Matches(
        string? value,
        string? phrase,
        KeywordMatchMode mode = KeywordMatchMode.ExactPhrase)
    {
        var normalizedValue = Normalize(value);
        var normalizedPhrase = Normalize(phrase);

        if (normalizedValue.Length == 0 || normalizedPhrase.Length == 0)
        {
            return false;
        }

        if (mode == KeywordMatchMode.AnyWord)
        {
            var words = normalizedValue.Split(' ', StringSplitOptions.RemoveEmptyEntries)
                .ToHashSet(StringComparer.Ordinal);
            return normalizedPhrase
                .Split(' ', StringSplitOptions.RemoveEmptyEntries)
                .Any(words.Contains);
        }

        // Phrase matching is token-boundary aware. It intentionally does
        // not perform fuzzy, partial, phonetic or digit substitution matching.
        return (" " + normalizedValue + " ")
            .Contains(" " + normalizedPhrase + " ", StringComparison.Ordinal);
    }

    private static string? DecodeUrl(string? value)
    {
        if (string.IsNullOrWhiteSpace(value) ||
            !Uri.TryCreate(value.Trim(), UriKind.Absolute, out var uri) ||
            (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps))
        {
            return null;
        }

        return Uri.UnescapeDataString(uri.AbsoluteUri);
    }

    private static string Normalize(string? value)
    {
        if (string.IsNullOrWhiteSpace(value))
        {
            return string.Empty;
        }

        var source = value.Normalize(NormalizationForm.FormKC).ToLowerInvariant();
        var decomposed = source.Normalize(NormalizationForm.FormD);
        var output = new StringBuilder(decomposed.Length);
        var pendingSpace = false;

        foreach (var character in decomposed)
        {
            var category = CharUnicodeInfo.GetUnicodeCategory(character);
            if (category is UnicodeCategory.NonSpacingMark or
                UnicodeCategory.SpacingCombiningMark or
                UnicodeCategory.EnclosingMark or
                UnicodeCategory.Format)
            {
                continue;
            }

            if (char.IsLetterOrDigit(character))
            {
                if (pendingSpace && output.Length > 0)
                {
                    output.Append(' ');
                }

                output.Append(character);
                pendingSpace = false;
            }
            else
            {
                pendingSpace = output.Length > 0;
            }
        }

        return output.ToString();
    }
}
