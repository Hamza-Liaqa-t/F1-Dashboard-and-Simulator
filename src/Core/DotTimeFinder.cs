namespace Core;

public static class DotTimeFinder
{
    // Pass in one car's dots, earliest first.
    // Keep Find public so Core.Tests can call it directly.
    public static DotTimeResult Find(ReadOnlySpan<Dot> dots, double seconds)
    {
        // A dot at zero seconds still counts, so use null until we find an earlier dot.
        Dot? previousDot = null;

        foreach (var currentDot in dots)
        {
            if (currentDot.Seconds == seconds)
                return currentDot;

            if (currentDot.Seconds < seconds)
            {
                previousDot = currentDot;
                continue;
            }

            // we've passed the requested time. If this is the first dot,
            // the request was before the recording started.
            if (previousDot is null)
                return new NoCurrentDots();

            return new DotsBeforeAfter(previousDot, currentDot);
        }

        // Either the car has no dots or the replay has gone past the last one.
        return new NoCurrentDots();
    }
}