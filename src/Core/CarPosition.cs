namespace Core;

public static class CarPosition
{
    public static Dot? At(Car car
                          , double seconds)
    {
        var result = DotTimeFinder.Find(car.Dots
                                        , seconds);

        // no calc needed
        if (result.Value is Dot exact)
            return exact;

        // estimate position between the two recorded dots
        if (result.Value is not DotsBeforeAfter(var start, var end)) return null;

        // recordings aren't uniformly timed
        var duration = end.Seconds - start.Seconds;

        // time passed since previous recording
        var elapsed = seconds - start.Seconds;

        // 0 = previous dot, 0.5 = halfway, 1 = next dot
        var progress = elapsed / duration;

        // difference between coordinates multiplied by progress
        var x = start.X + (end.X - start.X) * progress;
        var y = start.Y + (end.Y - start.Y) * progress;

        // temporary position, keep original recordings untouched
        return new Dot(x
            , y
            , seconds);

        // requested time outside recorded positions
    }
}
