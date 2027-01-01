namespace Core;

public static class Track
{
    public static Dot[] GetLapDots(Car car
                                   , Lap lap)
    {
        var selected = new List<Dot>();

        if (lap.Duration is not double duration)
            return [];

        // In the race, a lap might begin later, so include its duration from the start time.
        var end = lap.Start + duration;

        foreach (var dot in car.Dots)
        {
            if (dot.Seconds >= lap.Start && dot.Seconds <= end)
                selected.Add(dot);
        }

        return selected.ToArray();
    }

    public static double? GetClosedLength(Dot[] dots)
    {
        if (dots.Length < 3)
            return null;

        // first step closes the loop like the polygon
        // ends with last.
        var previous = dots[0];
        double length = 0;

        foreach (var dot in dots)
        {
            // use the spacing difference between each pair of dots since variation
            var dx = dot.X - previous.X;
            var dy = dot.Y - previous.Y;

            length += Math.Sqrt(dx * dx + dy * dy);
            previous = dot;
        }

        return double.IsFinite(length) && length > 0 ? length : null;
    }

    public static double? GetMetresPerUnit(double? lapUnits
                                          , double? officialMetres
                                          , bool completeLap)
    {
        // use a full circuit and the designated distance for the same track layout
        if (!completeLap || officialMetres is not double metres ||
            !double.IsFinite(metres) || metres <= 0)
            return null;

        // If all the dots are in the same position, there's no distance to calculate.
        if (lapUnits is not double units || !double.IsFinite(units) || units <= 0)
            return null;

        // perhaps examine multiple pristine laps to assess the degree of scale variation
        var scale = metres / units;
        return double.IsFinite(scale) && scale > 0 ? scale : null;
    }

    public static string GetViewBox(Dot[] dots)
    {
        var minX = dots.Min(dot => dot.X);
        var maxX = dots.Max(dot => dot.X);
        var minY = dots.Min(dot => dot.Y);
        var maxY = dots.Max(dot => dot.Y);

        // padding both sides so line stays clear of edge
        var padding = 10;
        var left = minX - padding;
        var top = -maxY - padding;
        var width = maxX - minX + padding * 2;
        var height = maxY - minY + padding * 2;

        return FormattableString.Invariant($"{left} {top} {width} {height}");
    }

    public static (double X, double Y) ToSvg(Dot dot)
    {
        // SVG y grows down the page, so flip y only
        return (dot.X, -dot.Y);
    }

    public static string GetPoints(Dot[] dots)
    {
        var svgPoints = dots.Select(ToSvg);
        return string.Join(" "
                           , svgPoints.Select(point => FormattableString.Invariant($"{point.X},{point.Y}")));
    }
}
