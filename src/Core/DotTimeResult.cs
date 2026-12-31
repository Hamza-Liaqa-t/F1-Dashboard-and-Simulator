namespace Core;

// The car has no samples or  requested time is outside its recorded range.

public sealed record NoCurrentDots;

// new C# 15 feature is here cos any of these can be possible answers used, any assignments used
public union DotTimeResult(Dot, DotsBeforeAfter, NoCurrentDots);

