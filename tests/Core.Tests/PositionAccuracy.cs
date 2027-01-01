using Core;

namespace Core.Tests;

public static class PositionAccuracy
{
    public static IEnumerable<double> MeasureErrors(Car car)
    {
        var dots = car.Dots;

        // first and last dot don't have recordings on both sides
        for (int index = 1; index < dots.Length - 1; index++)
        {
            var previousDot = dots[index - 1];
            var currentDot = dots[index];
            var nextDot = dots[index + 1];

            // only pass surrounding dots so actual position stays hidden
            var sampleCar = car with
            {
                Dots = [previousDot, nextDot]
            };

            // use the same calculation method as in replay
            var estimatedPosition = CarPosition.At(sampleCar
                                                   , currentDot.Seconds);

            if (estimatedPosition == null)
                continue;

            // estimated and recorded coordinates' discrepancy
            var deltaX = currentDot.X - estimatedPosition.X;
            var deltaY = currentDot.Y - estimatedPosition.Y;

            // distance in a straight line between the two positions
            var distanceError = Math.Sqrt(deltaX * deltaX + deltaY * deltaY);

            yield return distanceError;
        }
    }
}
