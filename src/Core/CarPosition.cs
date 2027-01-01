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

        // use earlier dot so car doesn't jump ahead between recordings
        if (result.Value is DotsBeforeAfter pair)
            return pair.Before;

        return null;
    }
}
