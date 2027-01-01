namespace Core;

public static class Track
{
    public static Dot[] GetLapDots(Car car
                                   , Lap lap)
    {
        var selected = new List<Dot>();

        if (lap.Duration is null)
            return [];

        foreach (var dot in car.Dots)
        {
            if (dot.Seconds >= lap.Start && dot.Seconds <= lap.Duration)
                selected.Add(dot);
        }

        return selected.ToArray();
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

    public static string GetPoints(Dot[] dots)
    {
        // y goes down on page so flip it
        return string.Join(" "
                           , dots.Select(dot => FormattableString.Invariant($"{dot.X},{-dot.Y}")));
    }
}
