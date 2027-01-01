namespace Core;

public record Car(int Number
                  , Dot[] Dots
                  , Lap[] Laps)
{
    public static Dot[] BuildDots(double[] seconds
                                  , double[] x
                                  , double[] y)
    {
        // same index in all 3 arrays = one recording
        if (seconds.Length != x.Length || seconds.Length != y.Length)
            throw new ArgumentException("Coordinate lengths differ");

        var dots = new Dot[seconds.Length];

        for (int i = 0; i < seconds.Length; i++)
        {
            // Find expects earliest first, nothing to compare at index 0
            if (i > 0 && seconds[i] <= seconds[i - 1])
                throw new ArgumentException("Times out of order");

            dots[i] = new Dot(x[i]
                              , y[i]
                              , seconds[i]);
        }

        return dots;
    }
}
